/**
 * AYBKK Student Journal API
 * Routes: /api/journal/checkin, /api/journal/profile, /api/journal/qr, /api/journal/students
 */

const express = require('express');
const router = express.Router();
const { staffOnly } = require('../lib/staff-key');
const { v4: uuidv4 } = require('uuid');
const QRCode = require('qrcode');

// Returns the client-facing origin for a request.  When the app sits behind
// a proxy (Cloudflare Worker, nginx, etc.) the proxy sets X-Forwarded-Host
// to the public domain; we prefer that over the Railway hostname so that
// QR codes and journal links work for users who access via the proxy.
// Quick-tunnel hosts (trycloudflare.com) rotate on every server restart, so a
// stored link or QR embedding one dies with the tunnel — those always resolve
// to the stable domain instead. Browsing through the tunnel is unaffected.
const STABLE_ORIGIN = process.env.PUBLIC_BASE_URL || 'https://aybkk-ashtanga.up.railway.app';
function siteOrigin(req) {
  const host = req.headers['x-forwarded-host'] || req.headers.host;
  const proto = (req.headers['x-forwarded-proto'] || 'https').split(',')[0].trim();
  if (!host) return STABLE_ORIGIN;
  if (/\.trycloudflare\.com$/i.test(host.split(':')[0])) return STABLE_ORIGIN;
  return `${proto}://${host}`;
}

// A Bangkok journal (bkk-…) is named by its aybkk.net profile, which staff can
// rename (Admin, Change name); the Neo4j node only kept the first name it got.
async function liveBkkName(req, id) {
  if (!req.pg || !/^bkk-/.test(String(id || ''))) return null;
  try {
    const r = await req.pg.query(`SELECT coalesce(k.name, m.name) AS name FROM bkk_members m
      LEFT JOIN bkk_members k ON k.id = m.merged_into WHERE m.journal_id = $1 ORDER BY m.merged_into NULLS FIRST LIMIT 1`, [id]);
    return (r.rows[0] && r.rows[0].name) || null;
  } catch (_) { return null; }
}

// Boonchu's Telegram hears of every journal entry an aybkk.net member writes (Boonchu, 10 Dec 2026): who, the
// practice day, what was hard, the note on the last asana and the practice note (their first words), and a link to
// the whole journal. Only a journal id that belongs to a profile (the name comes from it, never from the request),
// so a made-up bkk- id sends nothing; at most 3 pings an hour per journal and 60 in all, so nobody can flood
// the chat the payment alerts share. China workshop journals stay quiet. Fire and forget: never holds up the answer.
// Cut by characters, not UTF-16 halves: half an emoji makes Telegram refuse the whole message.
const oneLine = (v, n) => { const t = (Array.isArray(v) ? v.join(', ') : String(v || ''))
  .replace(/[\u0000-\u001f\u007f]+/g, ' ').replace(/\s+/g, ' ').trim();
  const a = Array.from(t.slice(0, 2 * n + 1));
  return a.length > n ? a.slice(0, n - 1).join('') + '…' : t; };
const PING_PER_JOURNAL_HOUR = 3, PING_PER_HOUR = 60, pingLast = new Map(), pingHour = [];
function journalPing(req, id, memberName, e) {
  const ready = req.app && req.app.locals && req.app.locals.bkkReady;
  if (!ready || !memberName || !/^bkk-/.test(String(id || ''))) return;
  const now = Date.now();
  const mine = (pingLast.get(id) || []).filter(t => now - t < 3600e3);
  if (mine.length >= PING_PER_JOURNAL_HOUR) return;
  while (pingHour.length && now - pingHour[0] > 3600e3) pingHour.shift();
  if (pingHour.length >= PING_PER_HOUR) return;
  mine.push(now); pingLast.set(id, mine); pingHour.push(now);
  if (pingLast.size > 5000) pingLast.clear();
  const name = memberName;
  const day = /^\d{4}-\d{2}-\d{2}$/.test(e.sessionDate || '')
    ? new Date(e.sessionDate + 'T12:00:00Z').toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', timeZone: 'UTC' })
    : 'today';
  const parts = [`✍️ Journal: ${oneLine(name, 60) || 'Student'} · ${day}`];
  if (e.isTap) parts.push(`${e.daysPracticed} day${Number(e.daysPracticed) === 1 ? '' : 's'} this week${e.bodyFeel ? ', body ' + oneLine(e.bodyFeel, 30) : ''}`);
  if (e.lastAsana) parts.push('last asana ' + oneLine(e.lastAsana, 40));
  const hard = oneLine(e.difficultToday, 60);
  if (hard) parts.push('hard: ' + hard);
  const asanaNote = oneLine(e.lastAsanaNote, 100);
  if (asanaNote) parts.push(`last asana: "${asanaNote}"`);
  const note = oneLine(e.practiceNotes, 160);
  if (note) parts.push(`"${note}"`);
  const base = (process.env.PUBLIC_BASE_URL || 'https://cn.aybkk.net').replace(/\/$/, '');
  const text = parts.join(' · ') + `\n${base}/my-journal.html?id=${encodeURIComponent(id)}`;
  Promise.resolve(ready)
    .then(bk => bk && typeof bk.notify === 'function' ? bk.notify(text) : null)
    .catch(err => console.warn('[journal] ping failed:', err.message));
}

// Debug: test route
router.get('/_test', (req, res) => {
  res.json({ ok: true, routes: router.stack.map(l => l.route?.path).filter(Boolean) });
});

// ============================================
// STUDENT SELF-ASSESSMENT ROUTES
// ============================================

// POST /api/journal/checkin - Student submits self-assessment
router.post('/checkin', async (req, res) => {
  const session = req.driver.session();
  try {
    const { studentId, studentName, lastAsana, vinyasa, bandha, stableToday, difficultToday, lastAsanaNote, practiceNotes, sessionDate, platform, location, daysPracticed, bodyFeel, weekOf } = req.body;

    // Two check-in shapes share this route:
    //  - classic: the original four self-assessment answers
    //  - tap: the ten-second weekly check-in (daysPracticed 0-6, bodyFeel), no writing required
    const isTap = daysPracticed !== undefined && daysPracticed !== null && daysPracticed !== '';
    if (!isTap && (!vinyasa || !bandha || !stableToday || !difficultToday)) {
      return res.status(400).json({ error: 'Missing required fields: vinyasa, bandha, stableToday, difficultToday' });
    }
    if (isTap && (isNaN(Number(daysPracticed)) || Number(daysPracticed) < 0 || Number(daysPracticed) > 7)) {
      return res.status(400).json({ error: 'daysPracticed must be 0-7' });
    }

    // Check if student exists
    let student = null;
    if (studentId) {
      const findResult = await session.run(
        'MATCH (s:Student {id: $id}) RETURN s',
        { id: studentId }
      );
      if (findResult.records.length > 0) {
        student = findResult.records[0].get('s');
      }
    }

    // If no studentId or student not found, try to find by name. Never for a
    // Bangkok member's journal id (bkk-…): a name is not a person, and a match
    // would write into someone else's journal. A node with no id of its own
    // (old imports) can't take an entry either, so it doesn't count as found.
    if (!student && studentName && !/^bkk-/.test(String(studentId || ''))) {
      const findByName = await session.run(
        "MATCH (s:Student {name: $name}) WHERE s.id IS NOT NULL AND NOT s.id STARTS WITH 'bkk-' RETURN s LIMIT 1",
        { name: studentName }
      );
      if (findByName.records.length > 0) {
        student = findByName.records[0].get('s');
      }
    }

    // If still no student but we have an ID + name from the URL (existing Reserv student
    // opening their journal for the first time, or a workshop student), auto-create the
    // Neo4j node so they're not bounced to registration.
    if (!student && studentId && studentName) {
      const created = await session.run(`
        MERGE (s:Student {id: $id})
        ON CREATE SET
          s.name = $name,
          s.location = $location,
          s.language = $language,
          s.classType = $classType,
          s.isActive = true,
          s.createdAt = datetime($now),
          s.autoCreatedFromCheckin = true
        RETURN s
      `, {
        id: studentId,
        name: studentName,
        location: location || 'bangkok',
        language: req.body.language || (location === 'bangkok' ? 'th' : 'en'),
        classType: location === 'bangkok' ? 'shala-regular' : (location || 'unknown'),
        now: new Date().toISOString()
      });
      student = created.records[0].get('s');
    }

    // If still no student (truly anonymous fresh user — no id, no name), prompt registration
    if (!student) {
      return res.status(404).json({
        error: 'Student not found',
        needsProfile: true,
        message: 'Please create your profile first by filling in your details below.'
      });
    }

    const studentIdVal = student.properties.id;
    const checkinId = uuidv4();
    const day = sessionDate || new Date().toISOString().split('T')[0];
    const now = new Date().toISOString();

    // Create self-assessment node linked to student. We snapshot the student's
    // CURRENT photoUrl onto this assessment so that even if they skip the photo
    // step, this entry has a pinned versioned URL — and a *future* photo upload
    // for a different entry won't retroactively change this one.
    await session.run(`
      MATCH (s:Student {id: $studentId})
      CREATE (sa:SelfAssessment {
        id: $id,
        type: $type,
        lastAsana: $lastAsana,
        lastAsanaNote: $lastAsanaNote,
        vinyasa: $vinyasa,
        bandha: $bandha,
        stableToday: $stableToday,
        difficultToday: $difficultToday,
        practiceNotes: $practiceNotes,
        daysPracticed: $daysPracticed,
        bodyFeel: $bodyFeel,
        weekOf: $weekOf,
        sessionDate: $sessionDate,
        platform: $platform,
        location: $location,
        photoUrl: s.photoUrl,
        checkedInAt: datetime($checkedInAt)
      })
      CREATE (s)-[:HAS_SELF_ASSESSMENT]->(sa)
      RETURN sa
    `, {
      id: checkinId,
      studentId: studentIdVal,
      type: isTap ? 'tap' : 'classic',
      lastAsana: lastAsana || '',
      lastAsanaNote: lastAsanaNote || '',
      vinyasa: vinyasa || '',
      bandha: bandha || '',
      stableToday: stableToday || '',
      difficultToday: difficultToday || '',
      practiceNotes: practiceNotes || '',
      daysPracticed: isTap ? Math.round(Number(daysPracticed)) : null,
      bodyFeel: bodyFeel || null,
      weekOf: weekOf || null,
      sessionDate: day,
      platform: platform || 'web',
      location: location || 'unknown',
      checkedInAt: now
    });

    const live = await liveBkkName(req, student.properties.id);
    if (live && live !== student.properties.name) {
      await session.run('MATCH (s:Student {id: $id}) SET s.name = $name', { id: student.properties.id, name: live });
    }
    journalPing(req, studentId === studentIdVal ? studentIdVal : null, live,
      { isTap, daysPracticed, bodyFeel, lastAsana, lastAsanaNote, difficultToday, practiceNotes, sessionDate: day });
    res.json({ 
      success: true, 
      checkinId,
      studentName: live || student.properties.name,
      checkedInAt: now
    });
  } catch (error) {
    console.error('Checkin error:', error);
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// POST /api/journal/profile - Create new student profile
router.post('/profile', async (req, res) => {
  const session = req.driver.session();
  try {
    const { name, lineId, wechatId, phone, email, isChineseStudent, classType, language, location, platform } = req.body;

    if (!name) {
      return res.status(400).json({ error: 'Name is required' });
    }

    const studentId = uuidv4();
    const now = new Date().toISOString();
    const lang = language || 'zh';
    const loc = location || 'unknown';
    const journalLink = `${siteOrigin(req)}/student.html?id=${studentId}`
      + `&name=${encodeURIComponent(name)}`
      + `&lang=${lang}`
      + `&location=${loc}`;

    // Check if student with same name exists
    const existing = await session.run(
      'MATCH (s:Student {name: $name}) RETURN s LIMIT 1',
      { name }
    );

    if (existing.records.length > 0) {
      const props = existing.records[0].get('s').properties;
      return res.status(409).json({
        error: 'Student with this name already exists',
        studentId: props.id,
        journalLink: props.journalLink || null,
        name
      });
    }

    // Create new student node
    await session.run(`
      CREATE (s:Student {
        id: $id,
        name: $name,
        lineId: $lineId,
        wechatId: $wechatId,
        phone: $phone,
        email: $email,
        isChineseStudent: $isChineseStudent,
        classType: $classType,
        language: $language,
        location: $location,
        platform: $platform,
        journalLink: $journalLink,
        createdAt: datetime($createdAt),
        isActive: true
      })
      RETURN s
    `, {
      id: studentId,
      name,
      lineId: lineId || null,
      wechatId: wechatId || null,
      phone: phone || null,
      email: email || null,
      isChineseStudent: isChineseStudent || false,
      classType: classType || 'regular',
      language: lang,
      location: loc,
      platform: platform || 'web',
      journalLink,
      createdAt: now
    });

    // Generate QR code for this student
    const qrUrl = `${siteOrigin(req)}/student?id=${studentId}`;
    const qrDataUrl = await QRCode.toDataURL(qrUrl, {
      width: 300,
      margin: 2,
      color: { dark: '#000000', light: '#FFFFFF' }
    });

    res.json({
      success: true,
      studentId,
      name,
      journalLink,
      qrUrl,
      qrDataUrl
    });
  } catch (error) {
    console.error('Profile creation error:', error);
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// GET /api/journal/student/:id - Get student with history (PracticeLog + SelfAssessment)
// GET /api/journal/weekly-recap?workshop=<tag>&weekOf=<YYYY-MM-DD (Monday)>
// Cohort stats for the Sunday Transmission pack: how many checked in during
// the week, how many practiced 4+ days (tap check-ins), photos shared.
router.get('/weekly-recap', staffOnly, async (req, res) => {
  const { workshop, weekOf } = req.query;
  if (!workshop || !weekOf || !/^\d{4}-\d{2}-\d{2}$/.test(weekOf)) {
    return res.status(400).json({ error: 'workshop and weekOf=YYYY-MM-DD required' });
  }
  const start = weekOf + 'T00:00:00Z';
  const endDate = new Date(weekOf + 'T00:00:00Z');
  endDate.setUTCDate(endDate.getUTCDate() + 7);
  const end = endDate.toISOString();
  const session = req.driver.session();
  try {
    const result = await session.run(`
      MATCH (s:Student) WHERE s.workshop = $workshop
      OPTIONAL MATCH (s)-[:HAS_SELF_ASSESSMENT]->(sa:SelfAssessment)
      WHERE sa.checkedInAt >= datetime($start) AND sa.checkedInAt < datetime($end)
      WITH s, collect(sa) AS entries
      RETURN count(s) AS cohort,
             sum(CASE WHEN size(entries) > 0 THEN 1 ELSE 0 END) AS checkedIn,
             sum(CASE WHEN any(e IN entries WHERE e.daysPracticed >= 4) THEN 1 ELSE 0 END) AS practiced4plus,
             sum(reduce(acc = 0, e IN entries | acc + CASE WHEN e.photoUrls IS NOT NULL THEN 1 ELSE 0 END)) AS photos
    `, { workshop, start, end });
    const r = result.records[0];
    const num = v => (v && typeof v.toNumber === 'function') ? v.toNumber() : Number(v) || 0;
    res.json({
      workshop, weekOf,
      cohort: num(r.get('cohort')),
      checkedIn: num(r.get('checkedIn')),
      practiced4plus: num(r.get('practiced4plus')),
      photos: num(r.get('photos'))
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

router.get('/student/:id', async (req, res) => {
  const session = req.driver.session();
  try {
    const result = await session.run(`
      MATCH (s:Student {id: $id})
      OPTIONAL MATCH (s)-[:HAS_PRACTICE_LOG]->(pl:PracticeLog)
      OPTIONAL MATCH (s)-[:HAS_SELF_ASSESSMENT]->(sa:SelfAssessment)
      WITH s,
           collect(DISTINCT {
             id: coalesce(pl.id, ''),
             vinyasa: pl.vinyasa,
             bandha: pl.bandha,
             stableToday: pl.stableToday,
             difficultToday: pl.difficultToday,
             practiceNotes: pl.practiceNotes,
             lastAsana: coalesce(pl.lastAsana, pl.lastAsanaNote, ''),
             sessionDate: pl.sessionDate,
             checkedInAt: toString(pl.checkedInAt),
             photoUrl: pl.photoUrl,
             photoUrls: pl.photoUrls,
             source: 'practice_log'
           }) as practiceLogs,
           collect(DISTINCT {
             id: coalesce(sa.id, ''),
             vinyasa: sa.vinyasa,
             bandha: sa.bandha,
             stableToday: sa.stableToday,
             difficultToday: sa.difficultToday,
             practiceNotes: sa.practiceNotes,
             lastAsana: coalesce(sa.lastAsana, sa.lastAsanaNote, ''),
             sessionDate: sa.sessionDate,
             checkedInAt: toString(sa.checkedInAt),
             photoUrl: sa.photoUrl,
             photoUrls: sa.photoUrls,
             source: 'self_assessment'
           }) as selfAssessments
      RETURN s, practiceLogs, selfAssessments
    `, { id: req.params.id });

    if (result.records.length === 0) {
      return res.status(404).json({ error: 'Student not found' });
    }

    const record = result.records[0];
    const s = record.get('s').properties;
    const practiceLogs = (record.get('practiceLogs') || []).filter(a => a && a.vinyasa);
    const selfAssessments = (record.get('selfAssessments') || []).filter(a => a && a.vinyasa);

    // Merge both sources, deduplicate by sessionDate, sort newest first
    const allAssessments = [...practiceLogs, ...selfAssessments]
      .sort((a, b) => (b.sessionDate || '').localeCompare(a.sessionDate || ''));

    res.json({
      id: s.id,
      name: (await liveBkkName(req, s.id)) || s.name,
      lineId: s.lineId,
      wechatId: s.wechatId,
      photoUrl: s.photoUrl || null,
      isChineseStudent: s.isChineseStudent,
      classType: s.classType,
      language: s.language || null,
      location: s.location || null,
      createdAt: s.createdAt,
      assessments: allAssessments,
      assessmentCount: allAssessments.length
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// GET /api/journal/students - List all students (for teacher view)
router.get('/students', staffOnly, async (req, res) => {
  const session = req.driver.session();
  try {
    const { isChinese, hasAssessment } = req.query;
    
    let whereClause = '';
    const params = {};
    
    if (isChinese === 'true') {
      whereClause = 'WHERE s.isChineseStudent = true';
      params.isChinese = true;
    }
    
    let query = `
      MATCH (s:Student)
      ${whereClause}
      OPTIONAL MATCH (s)-[:HAS_PRACTICE_LOG]->(pl:PracticeLog)
      OPTIONAL MATCH (s)-[:HAS_SELF_ASSESSMENT]->(sa:SelfAssessment)
      WITH s,
           count(DISTINCT pl) + count(DISTINCT sa) as assessmentCount,
           max(coalesce(pl.sessionDate, sa.sessionDate)) as lastDate
      WHERE s.isActive = true
    `;

    if (hasAssessment === 'true') {
      query += ' AND assessmentCount > 0';
    }

    query += `
      RETURN s.id as id, s.name as name, s.isChineseStudent as isChineseStudent,
             s.classType as classType, s.createdAt as createdAt,
             s.photoUrl as photoUrl, s.location as location, s.workshop as workshop,
             lastDate, assessmentCount
      ORDER BY s.name ASC
    `;

    const result = await session.run(query, params);

    const students = result.records.map(r => ({
      id: r.get('id'),
      name: r.get('name'),
      isChineseStudent: r.get('isChineseStudent'),
      classType: r.get('classType'),
      // location/workshop let teacher rosters (e.g. gz-students.html) filter by
      // city reliably instead of guessing from the id prefix.
      location: r.get('location') || null,
      workshop: r.get('workshop') || null,
      photoUrl: r.get('photoUrl') || null,
      createdAt: r.get('createdAt'),
      lastDate: r.get('lastDate'),
      assessmentCount: Number(r.get('assessmentCount') || 0)
    }));

    res.json({ students, count: students.length });
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// GET /api/journal/profile/:id - Get student orientation profile (for teacher summary card)
router.get('/profile/:id', staffOnly, async (req, res) => {
  const session = req.driver.session();
  try {
    const { id } = req.params;

    // Try by workshop ID first, then by name match across both ID systems
    const result = await session.run(`
      MATCH (s:Student)
      WHERE s.id = $id
      OPTIONAL MATCH (s)-[:HAS_SELF_ASSESSMENT]->(sa:SelfAssessment)
      WITH s, sa ORDER BY sa.checkedInAt DESC
      WITH s, collect(sa)[0..5] as recentAssessments, count(sa) as totalCheckins
      RETURN s, recentAssessments, totalCheckins
    `, { id });

    if (result.records.length === 0) {
      return res.status(404).json({ error: 'Student not found' });
    }

    const record = result.records[0];
    const s = record.get('s').properties;
    const recent = record.get('recentAssessments').filter(Boolean).map(sa => sa.properties);
    const totalCheckins = record.get('totalCheckins').toInt();

    res.json({
      id: s.id,
      name: s.name,
      englishName: s.englishName || null,
      chineseName: s.chineseName || null,
      city: s.city || null,
      yearsPractice: s.yearsPractice || null,
      lastAsana: s.lastAsana || null,
      difficulties: s.difficulties || [],
      injury: s.injury || null,
      classType: s.classType || null,
      oriented: s.oriented || false,
      totalCheckins,
      recentAssessments: recent
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// GET /api/journal/profiles - Bulk fetch all student profiles (for teacher summary cards)
router.get('/profiles', staffOnly, async (req, res) => {
  const session = req.driver.session();
  try {
    const result = await session.run(`
      MATCH (s:Student {classType: 'chinese-workshop'})
      WHERE s.oriented = true
      OPTIONAL MATCH (s)-[:HAS_SELF_ASSESSMENT]->(sa:SelfAssessment)
      WITH s, sa ORDER BY sa.checkedInAt DESC
      WITH s, collect(sa)[0..3] as recentAssessments, count(sa) as totalCheckins
      RETURN s.id as id, s.name as name, s.englishName as englishName, 
             s.chineseName as chineseName, s.city as city,
             s.yearsPractice as yearsPractice, s.lastAsana as lastAsana,
             s.difficulties as difficulties, s.injury as injury,
             s.classType as classType, totalCheckins,
             recentAssessments
      ORDER BY s.name
    `);

    const profiles = result.records.map(r => ({
      id: r.get('id'),
      name: r.get('name'),
      englishName: r.get('englishName'),
      chineseName: r.get('chineseName'),
      city: r.get('city'),
      yearsPractice: r.get('yearsPractice'),
      lastAsana: r.get('lastAsana'),
      difficulties: r.get('difficulties'),
      injury: r.get('injury'),
      classType: r.get('classType'),
      totalCheckins: r.get('totalCheckins').toInt(),
      recentAssessments: r.get('recentAssessments').filter(Boolean).map(sa => sa.properties)
    }));

    res.json({ profiles, count: profiles.length });
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// GET /api/journal/qr/:studentId - Get QR code for student
// The QR must deep-link the student straight into THEIR journal, in the right
// language and workshop. Encoding only ?id= dropped the student on a blank
// registration form (no name) defaulting to the Bangkok/English experience
// (no lang/location), so a Guangzhou student scanning their code could neither
// recognise the page nor write into their existing journal. We look the student
// up and carry name + language + location into the link (query overrides win).
router.get('/qr/:studentId', async (req, res) => {
  const session = req.driver.session();
  try {
    const { studentId } = req.params;

    let name = req.query.name || '';
    let language = req.query.lang || '';
    let location = req.query.location || '';
    try {
      const r = await session.run(
        'MATCH (s:Student {id: $id}) RETURN s.name AS name, s.language AS language, s.location AS location',
        { id: studentId }
      );
      if (r.records.length) {
        name = name || r.records[0].get('name') || '';
        language = language || r.records[0].get('language') || '';
        location = location || r.records[0].get('location') || '';
      }
    } catch (lookupErr) {
      // Non-fatal: fall back to an id-only link if the lookup fails.
      console.warn('QR student lookup failed:', lookupErr.message);
    }

    const qp = new URLSearchParams({ id: studentId });
    if (name) qp.set('name', name);
    if (language) qp.set('lang', language);
    if (location) qp.set('location', location);
    const targetUrl = `${siteOrigin(req)}/student.html?${qp.toString()}`;

    const qrDataUrl = await QRCode.toDataURL(targetUrl, {
      width: 300,
      margin: 2,
      color: { dark: '#000000', light: '#FFFFFF' }
    });

    res.json({ qrDataUrl, url: targetUrl, studentId });
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// POST /api/journal/qr/batch - Generate QR codes for multiple students
router.post('/qr/batch', async (req, res) => {
  const session = req.driver.session();
  try {
    const { studentIds } = req.body;
    
    if (!studentIds || !Array.isArray(studentIds)) {
      return res.status(400).json({ error: 'studentIds array required' });
    }

    const results = [];
    const baseUrl = `${siteOrigin(req)}/student`;

    for (const studentId of studentIds) {
      const qrDataUrl = await QRCode.toDataURL(`${baseUrl}?id=${studentId}`, {
        width: 300,
        margin: 2,
        color: { dark: '#000000', light: '#FFFFFF' }
      });
      results.push({ studentId, qrDataUrl });
    }

    res.json({ success: true, qrcodes: results });
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// GET /api/journal/comments/:studentId - Get teacher comments for a student (student-facing)
router.get('/comments/:studentId', async (req, res) => {
  const session = req.driver.session();
  try {
    const { studentId } = req.params;

    const result = await session.run(`
      MATCH (tc:TeacherComment)-[:ABOUT_STUDENT]->(s:Student)
      WHERE s.studentId = $studentId OR s.id = $studentId
      RETURN tc.id AS id, tc.teacher_name AS teacherName,
             tc.comment AS comment, tc.focus AS focus, tc.week_label AS weekLabel,
             tc.is_read AS isRead, toString(tc.created_at) AS createdAt
      ORDER BY tc.created_at DESC
      LIMIT 10
    `, { studentId });

    const comments = result.records.map(r => ({
      id: r.get('id'),
      teacherName: r.get('teacherName'),
      comment: r.get('comment'),
      focus: r.get('focus'),
      weekLabel: r.get('weekLabel'),
      isRead: r.get('isRead'),
      createdAt: r.get('createdAt')
    }));

    res.json({ comments, count: comments.length, latest: comments[0] || null });
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// POST /api/journal/comments - Teacher saves observation + next focus for a student.
// Always creates a new TeacherComment (history preserved); the latest one is the
// source of truth for both the teacher form (resume editing) and the student view.
router.post('/comments', async (req, res) => {
  const session = req.driver.session();
  try {
    const { studentId, comment, focus, teacherName, weekLabel } = req.body;
    if (!studentId) return res.status(400).json({ error: 'studentId is required' });
    if (!comment && !focus) return res.status(400).json({ error: 'comment or focus is required' });

    const commentId = uuidv4();
    const now = new Date().toISOString();

    const result = await session.run(`
      MATCH (s:Student {id: $studentId})
      CREATE (tc:TeacherComment {
        id: $id,
        comment: $comment,
        focus: $focus,
        teacher_name: $teacherName,
        week_label: $weekLabel,
        is_read: false,
        created_at: datetime($createdAt)
      })
      CREATE (tc)-[:ABOUT_STUDENT]->(s)
      RETURN tc.id AS id
    `, {
      studentId,
      id: commentId,
      comment: comment || '',
      focus: focus || '',
      teacherName: teacherName || 'Boonchu',
      weekLabel: weekLabel || '',
      createdAt: now
    });

    if (result.records.length === 0) {
      return res.status(404).json({ error: 'Student not found' });
    }

    res.json({ success: true, commentId });
  } catch (error) {
    console.error('Save comment error:', error);
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// POST /api/journal/comments/read - Mark comment as read (student confirms)
router.post('/comments/read', async (req, res) => {
  const session = req.driver.session();
  try {
    const { commentId } = req.body;
    if (!commentId) return res.status(400).json({ error: 'commentId is required' });

    await session.run(
      'MATCH (tc:TeacherComment {id: $commentId}) SET tc.is_read = true RETURN tc',
      { commentId }
    );

    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// GET /api/journal/history/:days - Get all self-assessments for last N days
router.get('/history/:days', staffOnly, async (req, res) => {
  const session = req.driver.session();
  try {
    const days = parseInt(req.params.days) || 7;
    const { isChinese } = req.query;
    
    let whereClause = '';
    if (isChinese === 'true') {
      whereClause = 'WHERE s.isChineseStudent = true';
    }

    const result = await session.run(`
      MATCH (s:Student)-[:HAS_SELF_ASSESSMENT]->(sa:SelfAssessment)
      ${whereClause}
      WITH s, sa
      WHERE sa.checkedInAt >= datetime() - duration({days: $days})
      RETURN s.id as studentId, s.name as studentName,
             s.isChineseStudent as isChineseStudent,
             coalesce(sa.location, s.location) as location,
             sa { .*, checkedInAt: toString(sa.checkedInAt) } as sa
      ORDER BY sa.checkedInAt DESC
    `, { days });

    const history = result.records.map(r => ({
      studentId: r.get('studentId'),
      studentName: r.get('studentName'),
      isChineseStudent: r.get('isChineseStudent'),
      location: r.get('location'),
      assessment: r.get('sa')
    }));

    res.json({ history, count: history.length });
  } catch (error) {
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// ============================================
// QUESTION BOARD (v2)
// Forum-style Q&A inside the journal. Students ask, teachers (Boonchu)
// curate + publish. Published questions appear in everyone's journal.
// Status: pending → published, or rejected.
// ============================================

function checkTeacherAuth(req) {
  const expected = process.env.TEACHER_TOKEN;
  if (!expected) return false;
  const got = req.headers['x-teacher-token'] || req.query.token;
  return got === expected;
}

// POST /api/journal/question — student creates a question.
router.post('/question', async (req, res) => {
  const session = req.driver.session();
  try {
    const { studentId, text, lang } = req.body;
    if (!studentId || !text || !text.trim()) {
      return res.status(400).json({ error: 'Missing studentId or text' });
    }
    const trimmed = text.trim();
    if (trimmed.length > 500) {
      return res.status(400).json({ error: 'Question too long (max 500 chars)' });
    }

    // Look up student so name + country/workshop denormalize onto the question.
    // A question is a record of a moment — student profile changes don't rewrite it.
    const studentResult = await session.run(
      'MATCH (s:Student {id: $id}) RETURN s LIMIT 1',
      { id: studentId }
    );
    if (studentResult.records.length === 0) {
      return res.status(404).json({ error: 'Student not found' });
    }
    const s = studentResult.records[0].get('s').properties;

    const id = uuidv4();
    const now = new Date().toISOString();

    await session.run(`
      MATCH (s:Student {id: $studentId})
      CREATE (q:Question {
        id: $id,
        text: $text,
        lang: $lang,
        askedAt: datetime($now),
        status: 'pending',
        studentName: $studentName,
        studentCountry: $studentCountry,
        workshop: $workshop
      })
      CREATE (s)-[:ASKED {at: datetime($now)}]->(q)
      RETURN q.id as id
    `, {
      studentId,
      id,
      text: trimmed,
      lang: lang || 'en',
      now,
      studentName: s.name || 'Student',
      studentCountry: s.location || s.country || '',
      workshop: s.classType || ''
    });

    res.json({ ok: true, id });
  } catch (error) {
    console.error('POST /question error:', error);
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// GET /api/journal/questions/queue — teacher curation queue (pending only).
router.get('/questions/queue', async (req, res) => {
  if (!checkTeacherAuth(req)) return res.status(401).json({ error: 'unauthorized' });
  const session = req.driver.session();
  try {
    const result = await session.run(`
      MATCH (q:Question)
      WHERE q.status = 'pending'
      RETURN q {
        .id, .text, .lang,
        .studentName, .studentCountry, .workshop,
        askedAt: toString(q.askedAt)
      } as q
      ORDER BY q.askedAt ASC
    `);
    const questions = result.records.map(r => r.get('q'));
    res.json({ questions, count: questions.length });
  } catch (error) {
    console.error('GET /questions/queue error:', error);
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// POST /api/journal/question/:id/answer — teacher answers + publishes.
// Body: { answerText, teacherName }, or { reject: true } to soft-delete.
router.post('/question/:id/answer', async (req, res) => {
  if (!checkTeacherAuth(req)) return res.status(401).json({ error: 'unauthorized' });
  const session = req.driver.session();
  try {
    const { id } = req.params;
    const { answerText, teacherName, reject } = req.body;

    if (reject) {
      const r = await session.run(
        `MATCH (q:Question {id: $id})
         SET q.status = 'rejected', q.rejectedAt = datetime()
         RETURN q.id as id`,
        { id }
      );
      if (r.records.length === 0) return res.status(404).json({ error: 'Question not found' });
      return res.json({ ok: true, status: 'rejected' });
    }

    if (!answerText || !answerText.trim()) {
      return res.status(400).json({ error: 'answerText required' });
    }
    const trimmed = answerText.trim();
    if (trimmed.length > 1500) {
      return res.status(400).json({ error: 'Answer too long (max 1500 chars)' });
    }

    const result = await session.run(`
      MATCH (q:Question {id: $id})
      WHERE q.status IN ['pending', 'published']
      SET q.answer = $answer,
          q.teacherName = $teacher,
          q.answeredAt = datetime(),
          q.publishedAt = coalesce(q.publishedAt, datetime()),
          q.status = 'published'
      RETURN q.id as id
    `, {
      id,
      answer: trimmed,
      teacher: (teacherName && teacherName.trim()) || 'Boonchu'
    });

    if (result.records.length === 0) {
      return res.status(404).json({ error: 'Question not found or rejected' });
    }
    res.json({ ok: true, status: 'published' });
  } catch (error) {
    console.error('POST /question/:id/answer error:', error);
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

// GET /api/journal/questions — public feed (published only).
router.get('/questions', async (req, res) => {
  const session = req.driver.session();
  try {
    const limit = Math.min(parseInt(req.query.limit) || 50, 200);
    const result = await session.run(`
      MATCH (q:Question)
      WHERE q.status = 'published'
      RETURN q {
        .id, .text, .lang, .answer,
        .studentName, .studentCountry, .workshop,
        .teacherName,
        askedAt: toString(q.askedAt),
        answeredAt: toString(q.answeredAt),
        publishedAt: toString(q.publishedAt)
      } as q
      ORDER BY q.publishedAt DESC
      LIMIT toInteger($limit)
    `, { limit });

    const questions = result.records.map(r => r.get('q'));
    res.json({ questions, count: questions.length });
  } catch (error) {
    console.error('GET /questions error:', error);
    res.status(500).json({ error: error.message });
  } finally {
    await session.close();
  }
});

module.exports = router;
