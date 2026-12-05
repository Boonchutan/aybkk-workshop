// End-to-end test of inbox.js against a real Postgres, with a fake Claude
// client and a fake Telegram so nothing is sent or billed.
process.env.LINE_CHANNEL_SECRET = 'line-secret';
process.env.META_APP_SECRET = 'meta-secret';
process.env.META_VERIFY_TOKEN = 'verify-me';
delete process.env.LINE_CHANNEL_ACCESS_TOKEN;
delete process.env.META_PAGE_TOKEN;
delete process.env.INBOX_KEY;
process.env.BKK_ADMIN_KEY = 'desk-key';
const crypto = require('crypto');
const express = require('express');
const { Pool } = require('pg');
const { mountInbox, telegram, realFit, REAL_FIT, REAL_FIT_ID, APPLY_PATH_RE, LEAD_PATH_RE } = require('../inbox.js');

// Own schema, so the fake timetable never touches the bkk tests' tables
const pool = new Pool({ connectionString: process.env.TEST_DATABASE_URL ||
  'postgres://test:test@127.0.0.1:5432/inboxtest', options: '-c search_path=inbox_test' });

let PASS = 0, FAIL = 0;
const ok = (name, cond, extra = '') => {
  if (cond) { PASS++; console.log(`  ✓ ${name}`); }
  else { FAIL++; console.log(`  ✗ ${name} ${extra}`); }
};
const wait = ms => new Promise(r => setTimeout(r, ms));
// Webhooks answer first and save after, so a slow machine (CI) needs more than a fixed pause.
const until = async (cond, ms = 5000) => {
  for (const end = Date.now() + ms; Date.now() < end; await wait(25)) if (await cond()) return true;
  return false;
};

const aiCalls = [];
let aiAnswer = { lane: 'hot', summary: 'First-timer wants Mysore tomorrow.', reply: 'Hi Anna, welcome! Come at [time].' };
const fakeAi = { messages: { create: async params => {
  aiCalls.push(params);
  return { stop_reason: 'end_turn', content: [{ type: 'text', text: JSON.stringify(aiAnswer) }] };
} } };
const alerts = [];

(async () => {
  await pool.query('DROP SCHEMA IF EXISTS inbox_test CASCADE');
  await pool.query('CREATE SCHEMA inbox_test');
  await pool.query(`CREATE TABLE bkk_class_slots (id SERIAL PRIMARY KEY, code TEXT, title TEXT, weekday INTEGER,
    start_time TEXT, is_online BOOLEAN DEFAULT false, active BOOLEAN DEFAULT true, only_date DATE)`);
  await pool.query(`INSERT INTO bkk_class_slots (code, title, weekday, start_time, is_online, only_date) VALUES
    ('a','Mysore (1st batch)',1,'05:30',false,NULL), ('b','Mysore (1st batch)',2,'05:30',false,NULL),
    ('c','[Online] Led Primary series',1,'06:30',true,NULL), ('d','Led Primary series',7,'07:00',false,'2026-12-30')`);
  // inbox.js counts each saved application in bkk-api.js's anonymous landing table; the same columns.
  await pool.query(`CREATE TABLE bkk_start_events (id SERIAL PRIMARY KEY, kind TEXT NOT NULL, src TEXT, lang TEXT, ch TEXT,
    created_at TIMESTAMPTZ DEFAULT now(), page TEXT NOT NULL DEFAULT 'start', tag TEXT)`);

  const app = express();
  // As in server.js: the application and first-step routes read their own bodies
  const jsonBody = express.json({ verify: (req, res, buf) => {
    if (/^\/(line|meta)\/webhook/.test(req.url)) req.rawBody = buf;
  } });
  app.use((req, res, next) => APPLY_PATH_RE.test(req.path) || LEAD_PATH_RE.test(req.path) ? next() : jsonBody(req, res, next));
  const inbox = mountInbox(app, { pgPool: pool, ai: fakeAi, burstMs: 150,
    notify: async text => { alerts.push(text); return true; } });
  app.post('/line/webhook', (req, res) => { inbox.takeLine(req); res.json({ ok: true }); });
  await wait(500);
  const srv = app.listen(0);
  const B = `http://127.0.0.1:${srv.address().port}`;

  const lineSend = (events, secret = 'line-secret') => {
    const body = JSON.stringify({ destination: 'Uoa', events });
    const sig = crypto.createHmac('sha256', secret).update(body).digest('base64');
    return fetch(B + '/line/webhook', { method: 'POST',
      headers: { 'Content-Type': 'application/json; charset=utf-8', 'X-Line-Signature': sig }, body });
  };
  const metaSend = (payload, secret = 'meta-secret') => {
    const body = JSON.stringify(payload);
    const sig = 'sha256=' + crypto.createHmac('sha256', secret).update(body).digest('hex');
    return fetch(B + '/meta/webhook', { method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Hub-Signature-256': sig }, body });
  };
  const lineText = (id, uid, text, type = 'user') => ({ type: 'message', timestamp: Date.now(),
    source: type === 'user' ? { type, userId: uid } : { type, groupId: 'G1', userId: uid },
    message: { id, type: 'text', text } });
  const readInbox = async (qs = '', key = 'inbox-key') => {
    const r = await fetch(B + '/api/inbox' + qs, { headers: { 'x-inbox-key': key } });
    return { status: r.status, body: await r.json() };
  };
  const readDesk = async (qs = '', headers = { 'x-bkk-key': 'desk-key' }) => {
    const r = await fetch(B + '/api/bkk/admin/inbox' + qs, { headers });
    return { status: r.status, body: await r.json() };
  };
  const rows = async () => (await pool.query('SELECT * FROM aybkk_inbox ORDER BY id')).rows;

  console.log('\n— LINE —');
  await lineSend([lineText('m0', 'Ufake', 'forged')], 'wrong-secret');
  await wait(100);
  ok('a forged signature stores nothing', (await rows()).length === 0);

  await lineSend([lineText('m1', 'Uanna', 'Hi, can I join Mysore tomorrow? First time')]);
  await lineSend([lineText('m2', 'Uanna', 'I am in Bangkok for one week')]);
  await lineSend([lineText('m1', 'Uanna', 'Hi, can I join Mysore tomorrow? First time')]);   // LINE redelivery
  await lineSend([lineText('g1', 'Ustaff', 'staff group chat', 'group')]);
  await lineSend([{ type: 'message', timestamp: Date.now(), source: { type: 'user', userId: 'Ubob' },
    message: { id: 'm3', type: 'sticker', packageId: '1', stickerId: '2' } }]);
  await until(async () => (await rows()).length >= 3);
  await wait(100);
  let r = await rows();
  ok('1:1 chats stored, redelivery deduped, group chat skipped', r.length === 3, `got ${r.length}`);
  ok('a sticker is kept as a placeholder', r.some(x => x.sender_id === 'Ubob' && x.text === '(sticker)'));

  console.log('\n— instant sort —');
  await wait(400);
  ok('a burst of two messages is sorted once', aiCalls.length === 1, `got ${aiCalls.length}`);
  ok('a sticker alone costs no AI call', !aiCalls.some(c => JSON.stringify(c).includes('(sticker)')));
  const call = aiCalls[0] || {};
  ok('uses Opus 5.5 with a JSON schema', call.model === 'claude-opus-5-5' &&
    call.output_config.format.type === 'json_schema' && call.output_config.effort === 'low');
  ok('the whole burst is in the prompt', /tomorrow/.test(call.messages[0].content) && /one week/.test(call.messages[0].content));
  ok('in-person class times are in the system prompt', /Mysore \(1st batch\) 05:30: Mon Tue/.test(call.system) &&
    !/Online/.test(call.system));
  ok('...and a class on one date only is not a weekly time', !/Led Primary series 07:00/.test(call.system));
  ok('one Telegram alert with the suggested reply', alerts.length === 1 && /🔥 LINE/.test(alerts[0]) &&
    /Suggested reply:\nHi Anna/.test(alerts[0]) && /tomorrow/.test(alerts[0]), alerts.join(' | '));
  r = await rows();
  const last = r.find(x => x.ext_id === 'line:m2');
  ok('sort result and alert time saved on the last message', last.triage && last.triage.lane === 'hot' && last.alerted_at);

  aiAnswer = { lane: 'later', summary: 'Says thanks.', reply: 'You are welcome!' };
  await lineSend([lineText('m4', 'Ucara', 'Thank you for today')]);
  await wait(400);
  ok('a "later" message is sorted but not pinged', aiCalls.length === 2 && alerts.length === 1);

  console.log('\n— Meta —');
  let v = await fetch(B + '/meta/webhook?hub.mode=subscribe&hub.verify_token=verify-me&hub.challenge=12345');
  ok('Meta URL check answers the challenge', v.status === 200 && await v.text() === '12345');
  v = await fetch(B + '/meta/webhook?hub.mode=subscribe&hub.verify_token=nope&hub.challenge=12345');
  ok('a wrong verify token is refused', v.status === 403);
  v = await metaSend({ object: 'instagram', entry: [] }, 'wrong');
  ok('an unsigned Meta post is refused', v.status === 403);

  const t = Date.now();
  v = await metaSend({ object: 'instagram', entry: [{ id: 'IG1', time: t, messaging: [
    { sender: { id: 'IGSID9' }, recipient: { id: 'IG1' }, timestamp: t, message: { mid: 'ig-m1', text: 'Price for teacher training?' } },
    { sender: { id: 'IG1' }, recipient: { id: 'IGSID9' }, timestamp: t + 1, message: { mid: 'ig-m2', text: 'Hi! How long have you practised?', is_echo: true } },
    { sender: { id: 'IGSID9' }, recipient: { id: 'IG1' }, timestamp: t + 2, read: { mid: 'ig-m2' } },
  ], changes: [
    { field: 'comments', value: { from: { id: 'IGU5', username: 'yogi_li' }, media: { id: 'MEDIA1' }, id: 'c1', text: 'Where is the shala?' } },
    { field: 'comments', value: { from: { id: 'IG1', username: 'aybkk' }, media: { id: 'MEDIA1' }, id: 'c2', parent_id: 'c1', text: 'Sukhumvit 31' } },
  ] }] });
  ok('a signed Instagram post is accepted', v.status === 200);
  await metaSend({ object: 'page', entry: [{ id: 'PAGE1', time: t, messaging: [
    { sender: { id: 'PSID3' }, recipient: { id: 'PAGE1' }, timestamp: t, message: { mid: 'fb-m1', attachments: [{ type: 'image' }] } },
  ], changes: [
    { field: 'feed', value: { item: 'comment', verb: 'add', comment_id: 'fc1', post_id: 'P1', from: { id: 'U77', name: 'Olga' }, message: 'Is there a class on Sunday?', created_time: Math.floor(t / 1000) } },
    { field: 'feed', value: { item: 'comment', verb: 'add', comment_id: 'fc2', post_id: 'P1', from: { id: 'PAGE1', name: 'AYBKK' }, message: 'Yes, 7am', parent_id: 'fc1', created_time: Math.floor(t / 1000) } },
    { field: 'feed', value: { item: 'comment', verb: 'add', comment_id: 'fc3', post_id: 'P1', parent_id: 'PAGE1_P1', from: { id: 'PAGE1', name: 'AYBKK' }, message: 'Class photos!', created_time: Math.floor(t / 1000) } },
    { field: 'feed', value: { item: 'reaction', verb: 'add', post_id: 'P1', from: { id: 'U78' } } },
  ] }] });
  await until(async () => (await rows()).length >= 11);
  await wait(100);
  r = await rows();
  const by = id => r.find(x => x.ext_id === id) || {};
  ok('IG DM stored as incoming', by('instagram:ig-m1').direction === 'in' && by('instagram:ig-m1').sender_id === 'IGSID9');
  ok('IG echo stored as our reply on the same thread', by('instagram:ig-m2').direction === 'out' && by('instagram:ig-m2').sender_id === 'IGSID9');
  ok('IG comment keeps username and post', by('instagram:c:c1').sender_name === '@yogi_li' && by('instagram:c:c1').ref === 'MEDIA1');
  ok('FB photo DM stored as a placeholder', by('facebook:fb-m1').text === '(image)');
  ok('FB comment stored, page reply marked as ours', by('facebook:c:fc1').direction === 'in' && by('facebook:c:fc2').direction === 'out');
  ok('our comment replies join the thread of the person answered', by('facebook:c:fc2').sender_id === 'U77' &&
    by('instagram:c:c2').sender_id === 'IGU5' && by('instagram:c:c2').direction === 'out');
  ok('our own top-level comments, reads and reactions are skipped', !by('facebook:c:fc3').id && r.length === 11, `got ${r.length}`);

  console.log('\n— /api/inbox —');
  let res = await readInbox();
  ok('no INBOX_KEY on the server → 503', res.status === 503);
  const deskAlone = await readDesk();
  ok('the Desk reads the inbox with x-bkk-key alone, no INBOX_KEY needed', deskAlone.status === 200
    && (deskAlone.body.threads || []).length === 7, JSON.stringify(deskAlone.body).slice(0, 200));
  process.env.INBOX_KEY = 'inbox-key';
  res = await readInbox('', 'wrong-key');
  ok('a wrong key → 401', res.status === 401);
  res = await readInbox('?since=not-a-date');
  ok('a bad since → 400', res.status === 400);
  res = await readInbox();
  const th = res.body.threads || [];
  const anna = th.find(x => x.sender === 'Uanna');
  ok('threads grouped per person', th.length === 7, `got ${th.length}`);
  ok('a thread carries its sort result', anna && anna.sorted && anna.sorted.lane === 'hot' && anna.alerted === true);
  ok('instant mode and signature failures reported', res.body.instant === true && res.body.lineBadSignatures === 1);
  const ig = th.find(x => x.sender === 'IGSID9');
  ok('our IG reply shows in its thread', ig && ig.messages.length === 2 && ig.messages[1].from === 'aybkk');

  const mark = new Date().toISOString();
  await wait(50);
  aiAnswer = { lane: 'hot', summary: 'x', reply: 'y' };
  await lineSend([lineText('m5', 'Uanna', 'Also, do you have mats?')]);
  await until(async () => (await rows()).some(x => x.ext_id === 'line:m5'));
  res = await readInbox(`?since=${encodeURIComponent(mark)}`);
  const anna2 = (res.body.threads || []).find(x => x.sender === 'Uanna');
  ok('since returns only threads with news, with earlier context', res.body.threads.length === 1 &&
    anna2.new === 1 && anna2.messages.length === 3 && anna2.messages[0].new === false);
  ok('an unsorted newer message hides the stale sort result', anna2.sorted === null);

  console.log('\n# /api/bkk/admin/inbox (the Desk, x-bkk-key)');
  const noKey = await readDesk('', {});
  const badKey = await readDesk('', { 'x-bkk-key': 'nope' });
  const inboxKeyOnly = await readDesk('', { 'x-inbox-key': 'inbox-key' });
  ok('401 without x-bkk-key, with a wrong one, or with the inbox key instead', noKey.status === 401 && badKey.status === 401
    && inboxKeyOnly.status === 401 && !noKey.body.threads && !badKey.body.threads && !inboxKeyOnly.body.threads);
  const logs = [], keep = [console.log, console.warn, console.error, console.info];
  console.log = console.warn = console.error = console.info = (...a) => logs.push(a.join(' '));
  const sinceQs = `?since=${encodeURIComponent(mark)}`;
  let both;
  try {
    both = await Promise.all([readInbox(), readDesk(), readInbox(sinceQs), readDesk(sinceQs), readInbox('?since=nope'), readDesk('?since=nope')]);
  } finally { [console.log, console.warn, console.error, console.info] = keep; }
  const [mAll, dAll, mNew, dNew, mBad, dBad] = both;
  const same = (a, b, skip) => { const x = { ...a }, y = { ...b }; for (const k of skip) { delete x[k]; delete y[k]; } return JSON.stringify(x) === JSON.stringify(y); };
  ok('same rows as /api/inbox: every thread and message, in the same order', mAll.status === 200 && dAll.status === 200
    && dAll.body.threads.length === 7 && same(mAll.body, dAll.body, ['now', 'since']), JSON.stringify([mAll.body.threads.length, dAll.body.threads.length]));
  ok('since works the same: only threads with news, with earlier context', dNew.status === 200 && dNew.body.threads.length === 1
    && dNew.body.threads[0].sender === 'Uanna' && dNew.body.threads[0].new === 1 && dNew.body.since === mark
    && same(mNew.body, dNew.body, ['now']), JSON.stringify(dNew.body).slice(0, 300));
  ok('a bad since is 400 on both', mBad.status === 400 && dBad.status === 400 && mBad.body.error === dBad.body.error);
  ok('no message text goes into the logs', !logs.some(l => /mats\?|Mysore tomorrow|teacher training|Sukhumvit/.test(l)), JSON.stringify(logs));

  console.log('\n— In-Depth Mysore applications —');
  await wait(400);   // let the last LINE burst finish its sort and ping first
  let ipN = 0;
  const apply = (body, ip = `10.0.0.${++ipN}`) => fetch(B + '/api/in-depth/apply', { method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Forwarded-For': ip }, body: JSON.stringify(body) });
  const good = (over = {}) => ({ name: 'Mei', email: 'Mei@Example.com', contact: 'WeChat mei123', country: 'China',
    call_lang: 'zh', primary: 'yes', rooms: 'yes', dates: 'yes', years: '6', mornings: 6, series: 'intermediate',
    teaching: 'yes', teach: 'A small Mysore room, 2 years', why: 'I want to understand why my students stop coming.',
    stuck: 'Kapotasana, for two years.', injury: '', video: 'https://youtu.be/abc123', heard: 'Instagram',
    question: '', consent: true, list: 'gen3-zh', website: '', ...over });
  const applied = async () => (await pool.query(`SELECT * FROM aybkk_inbox WHERE channel='apply' ORDER BY id`)).rows;
  const aiBefore = aiCalls.length, alertsBefore = alerts.length;

  let ar = await apply(good());
  let aj = await ar.json();
  await wait(100);
  let ap = await applied();
  ok('a good application is stored on channel apply', ar.status === 200 && aj.ok === true && ap.length === 1 &&
    ap[0].kind === 'application' && ap[0].direction === 'in', `${ar.status} ${JSON.stringify(aj)} ${ap.length}`);
  ok('one thread per email, named, with the video as ref', ap[0].sender_id === 'mei@example.com' &&
    ap[0].sender_name === 'Mei' && ap[0].ref === 'https://youtu.be/abc123');
  ok('the stored text names the list and carries every answer',
    /^In-Depth Mysore application, list gen3-zh \(Generation #3, the private Chinese page\)\n/.test(ap[0].text) &&
    /All 30 days in person: yes/.test(ap[0].text) && /Series now: Intermediate/.test(ap[0].text) && /Why this course, and why now:\nI want to understand/.test(ap[0].text) &&
    /Practice video:\nhttps:\/\/youtu.be\/abc123/.test(ap[0].text) && !/Pain or injury/.test(ap[0].text));
  // The entry bar from 18 Nov 2026: experience with the full Primary Series, and a Mysore class before.
  ok('the two entry answers are named in the bar\'s words, never "by heart" or led classes',
    /\nPrimary Series experience: yes\nPractised in a Mysore class before: yes\n/.test(ap[0].text)
    && !/by heart|led class/i.test(ap[0].text), ap[0].text.split('\n').slice(5, 9).join(' | '));
  ok('marked hot without an AI call, with the list stored', ap[0].triage && ap[0].triage.lane === 'hot' &&
    ap[0].triage.list === 'gen3-zh' && /list gen3-zh/.test(ap[0].triage.summary) && aiCalls.length === aiBefore);
  const ping = alerts[alerts.length - 1] || '';
  ok('one Telegram ping with country and fit only, no name', alerts.length === alertsBefore + 1 &&
    /^New In-Depth Mysore application, list gen3-zh \(Generation #3, the private Chinese page\), from China\n/.test(ping) &&
    /All 30 days: yes\. Call in Chinese\./.test(ping) && !ping.includes('Mei') &&
    !/mei123|example\.com|youtu|students stop/i.test(ping), ping);
  ok('the ping time is saved', !!ap[0].alerted_at);

  ar = await apply(good({ email: 'li@example.cn', name: 'Li', video: '链接: https://pan.baidu.com/s/1AbC-x 提取码: x1y2 \n--来自百度网盘的分享' }));
  ap = await applied();
  ok('a Baidu share text is accepted; the link is pulled out and the code kept', ar.status === 200 &&
    ap[1].ref === 'https://pan.baidu.com/s/1AbC-x' && /提取码: x1y2/.test(ap[1].text));

  // The public English page joins the priority list: no Gen #3 dates question.
  const en = good({ list: 'priority-en', email: 'anna@example.de', name: 'Anna', country: 'Germany', call_lang: 'en' });
  delete en.dates;
  let pingsBefore = alerts.length;
  ar = await apply(en);
  await wait(100);
  ap = await applied();
  let enRow = ap[ap.length - 1];
  ok('an English priority-list application needs no dates answer', ar.status === 200 && enRow.sender_id === 'anna@example.de',
    String(ar.status));
  ok('its text and triage say priority-en, with no 30-day line', enRow.triage.list === 'priority-en' &&
    /^In-Depth Mysore application, list priority-en \(priority list for the next English intake, the public English page\)\n/.test(enRow.text) &&
    !/30 days/.test(enRow.text) && !/30 days/.test(enRow.triage.summary), enRow.text.split('\n')[0]);
  const enPing = alerts[alerts.length - 1] || '';
  ok('its ping names the list and leaves out the dates', alerts.length === pingsBefore + 1 &&
    /^New In-Depth Mysore application, list priority-en \(priority list for the next English intake, the public English page\), from Germany\n/.test(enPing) &&
    !/30 days/.test(enPing) && /Call in English\./.test(enPing) && !enPing.includes('Anna'), enPing);
  ar = await apply(good({ list: 'priority-en', email: 'ben@example.de', dates: 'no' }));
  ap = await applied();
  enRow = ap[ap.length - 1];
  ok('a dates answer sent to the English list is not asked there, so it is dropped', ar.status === 200 &&
    enRow.sender_id === 'ben@example.de' && !/30 days/.test(enRow.text));

  const n = (await applied()).length;
  const fails = async (body, status, field, name) => {
    const r = await apply(body), j = await r.json();
    ok(name, r.status === status && (j.fields || []).includes(field) && (await applied()).length === n,
      `${r.status} ${JSON.stringify(j)}`);
  };
  const noVideo = good(); delete noVideo.video;
  await fails(noVideo, 400, 'video', 'no video link → 400, nothing stored');
  await fails(good({ video: 'my video is on my phone' }), 400, 'video', 'a video answer with no link → 400');
  await fails(good({ video: 'http://youtu.be/abc' }), 400, 'video', 'an http:// link → 400');
  await fails(good({ email: 'mei@example' }), 400, 'email', 'a bad email → 400');
  await fails(good({ consent: 'yes' }), 400, 'consent', 'consent must be a real tick → 400');
  await fails(good({ why: 'x'.repeat(2001) }), 400, 'why', 'a 2,001-character answer → 400');
  await fails(good({ name: 'N'.repeat(101) }), 400, 'name', 'a 101-character name → 400');
  await fails(good({ years: '6 years' }), 400, 'years', 'years must be a number → 400');
  await fails(good({ series: 'third' }), 400, 'series', 'an unknown series → 400');
  await fails(good({ mornings: '8' }), 400, 'mornings', '8 mornings a week → 400');
  await fails(good({ years: '61' }), 400, 'years', '61 years → 400');
  for (const k of ['contact', 'why', 'stuck']) await fails(good({ [k]: '  ' }), 400, k, `an empty ${k} → 400`);
  await fails(good({ primary: 'not_yet' }), 422, 'primary', 'no experience with the full Primary Series yet → 422, below the bar');
  await fails(good({ rooms: 'not_yet' }), 422, 'rooms', 'not yet in a Mysore class → 422');
  await fails(good({ dates: 'no' }), 422, 'dates', 'cannot come all 30 days → 422');
  const noDates = good(); delete noDates.dates;
  await fails(noDates, 400, 'dates', 'Generation #3 without the dates answer → 400');
  const noList = good(); delete noList.list;
  await fails(noList, 400, 'list', 'no list → 400');
  await fails(good({ list: 'gen4-zh' }), 400, 'list', 'an unknown list → 400');
  await fails(good({ list: ['gen3-zh'] }), 400, 'list', 'a list sent as an array → 400');
  await fails(good({ list: 'toString' }), 400, 'list', 'an inherited key is not a list → 400');

  const big = JSON.stringify(good({ email: 'big@example.com', filler: 'x'.repeat(70 * 1024) }));
  ar = await fetch(B + '/api/in-depth/apply', { method: 'POST', duplex: 'half',
    headers: { 'Content-Type': 'application/json', 'X-Forwarded-For': '10.7.7.7' },
    body: new ReadableStream({ start(c) { c.enqueue(new TextEncoder().encode(big)); c.close(); } }) });
  ok('a body over 64 KB, even sent in chunks → 413, nothing stored', ar.status === 413 && (await applied()).length === n,
    String(ar.status));
  for (const [i, p] of ['/api/in-depth/apply/', '/API/In-Depth/Apply'].entries()) {
    ar = await fetch(B + p, { method: 'POST', body: big,
      headers: { 'Content-Type': 'application/json', 'X-Forwarded-For': `10.7.8.${i}` } });
    ok(`the 64 KB limit also holds at ${p} → 413`, ar.status === 413 && (await applied()).length === n, String(ar.status));
  }
  ar = await fetch(B + '/api/in-depth/apply', { method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Forwarded-For': '10.7.7.8' }, body: '{"name":"<b>Mei</b>",' });
  const badJson = await ar.text();
  ok('broken JSON → 400 with no echo', ar.status === 400 && !/Mei/.test(badJson), badJson);

  const before = alerts.length;
  ar = await apply(good({ website: 'http://spam.example' }));
  aj = await ar.json();
  await wait(50);
  ok('a filled honeypot looks accepted but stores and pings nothing', ar.status === 200 && aj.ok === true &&
    (await applied()).length === n && alerts.length === before);

  ar = await apply(good({ email: 'bad', name: '<script>alert(1)</script>' }));
  const errText = await ar.text();
  ok('an error answer names fields only, never echoes input', ar.status === 400 && !/script|alert/.test(errText), errText);

  const evil = '<img src=x onerror=alert(1)>', evilWhy = '<script>alert("x")</script> & "quotes"';
  ar = await apply(good({ email: 'x@example.org', name: evil, why: evilWhy + '‮\u0007' }));
  const okText = await ar.text();
  ok('a good answer is exactly {"ok":true}', ar.status === 200 && okText === '{"ok":true}', okText);
  ap = await applied();
  const evilRow = ap[ap.length - 1];
  ok('text is stored as typed (escaping is the reader\'s job), control and bidi characters dropped',
    evilRow.sender_name === evil && evilRow.text.includes(evilWhy) &&
    !/[‮\u0007]/.test(evilRow.text));
  res = await readInbox(`?since=${encodeURIComponent(mark)}`);
  const ir = await fetch(B + '/api/inbox', { headers: { 'x-inbox-key': 'inbox-key' } });
  ok('the inbox serves applications as JSON, never as HTML', /^application\/json/.test(ir.headers.get('content-type')));
  const at = (res.body.threads || []).filter(x => x.channel === 'apply');
  const atEvil = at.find(x => x.sender === 'x@example.org');
  ok('applications show in GET /api/inbox, hot, with the video link and the list', at.length === 5 &&
    at.find(x => x.sender === 'anna@example.de').sorted.list === 'priority-en' &&
    at.find(x => x.sender === 'mei@example.com').sorted.list === 'gen3-zh' &&
    at.every(x => x.sorted && x.sorted.lane === 'hot') && at.find(x => x.sender === 'mei@example.com').messages[0].ref === 'https://youtu.be/abc123',
    JSON.stringify(at.map(x => x.sender)));
  ok('the JSON string round-trips exactly', atEvil && atEvil.name === evil && atEvil.messages[0].text.includes(evilWhy));

  const realFetch = global.fetch;
  let tgBody = null;
  process.env.TELEGRAM_BOT_TOKEN = 't'; process.env.BOONCHU_CHAT_ID = 'c';
  global.fetch = async (url, init) => { tgBody = JSON.parse(init.body); return { ok: true }; };
  try { await telegram(`New In-Depth Mysore application\n${evil}, China`); } finally { global.fetch = realFetch; }
  delete process.env.TELEGRAM_BOT_TOKEN; delete process.env.BOONCHU_CHAT_ID;
  ok('Telegram gets plain text (no parse_mode) and shows no link previews',
    tgBody && !('parse_mode' in tgBody) && tgBody.text.includes(evil) && tgBody.link_preview_options?.is_disabled === true);

  ar = await apply(good({ email: 'nl@example.com', name: 'Line\nTwo', country: 'https://evil.example/verify' }));
  await wait(50);
  ap = await applied();
  ok('a name stays on one line', ar.status === 200 && ap[ap.length - 1].sender_name === 'Line Two' &&
    /\nName: Line Two\n/.test(ap[ap.length - 1].text));
  ok('a link typed as the country stays out of the ping', /from \(see the inbox\)\n/.test(alerts[alerts.length - 1]) &&
    !/evil/.test(alerts[alerts.length - 1]), alerts[alerts.length - 1]);

  for (let i = 0; i < 3; i++) await apply(good({ email: 'same@example.com', name: `S${i}` }));
  ar = await apply(good({ email: 'SAME@example.com', name: 'S3' }));
  ok('a 4th application from one email in a day → 429', ar.status === 429 &&
    (await applied()).filter(x => x.sender_id === 'same@example.com').length === 3);

  const seed = (count, alerted) => pool.query(`INSERT INTO aybkk_inbox
      (channel, kind, direction, ext_id, sender_id, sender_name, text, sent_at, alerted_at)
    SELECT 'apply', 'application', 'in', 'apply:seed-' || $1 || '-' || g, 'seed-' || $1 || '-' || g || '@example.com',
      'Seed', 'seed', now(), CASE WHEN $2 THEN now() END FROM generate_series(1, $3::int) g`,
    [crypto.randomUUID(), alerted, count]);
  const pinged = async () => (await pool.query(`SELECT count(*)::int AS c FROM aybkk_inbox
    WHERE channel='apply' AND alerted_at > now() - interval '1 hour'`)).rows[0].c;
  await seed(10 - await pinged(), true);
  let pings = alerts.length;
  ar = await apply(good({ email: 'p1@example.com' }));
  await wait(100);
  ok('after 10 pings in an hour, one note says pings pause', ar.status === 200 && alerts.length === pings + 1 &&
    /Pings pause/.test(alerts[alerts.length - 1]), alerts[alerts.length - 1]);
  ar = await apply(good({ email: 'p2@example.com' }));
  await wait(100);
  ok('then applications are still saved, with no ping', ar.status === 200 && alerts.length === pings + 1 &&
    (await applied()).some(x => x.sender_id === 'p2@example.com'));
  let aipN = 0;
  const applyTogether = async (n, over) => (await Promise.all(Array.from({ length: n },
    (_, i) => apply(good(over(i)), `10.8.${Math.floor(++aipN / 250)}.${aipN % 250}`)))).map(r => r.status);
  let ast = await applyTogether(10, () => ({ email: 'burst.apply@example.com' }));
  ok('10 applications at once from one email: 3 saved, the rest 429', ast.filter(x => x === 200).length === 3 &&
    ast.filter(x => x === 429).length === 7 && (await applied()).filter(x => x.sender_id === 'burst.apply@example.com').length === 3,
    ast.join(','));

  const hourCount = async () => (await pool.query(`SELECT count(*)::int AS c FROM aybkk_inbox
    WHERE channel='apply' AND created_at > now() - interval '1 hour'`)).rows[0].c;
  await seed(198 - await hourCount(), false);
  ast = await applyTogether(8, i => ({ email: `hour${i}@example.com` }));
  ok('8 applications at once with 198 saved this hour: 2 saved, the rest 429', ast.filter(x => x === 200).length === 2 &&
    ast.filter(x => x === 429).length === 6 && await hourCount() === 200, `${ast.join(',')} ${await hourCount()}`);
  ar = await apply(good({ email: 'late@example.com' }));
  ok('200 applications in an hour from everywhere, then 429', ar.status === 429 &&
    !(await applied()).some(x => x.sender_id === 'late@example.com'), String(ar.status));

  const statuses = [];
  for (let i = 0; i < 11; i++) statuses.push((await apply({}, '10.9.9.9')).status);
  ok('10 tries an hour from one address, valid or not, then 429', statuses.slice(0, 10).every(s => s === 400) &&
    statuses[10] === 429, statuses.join(','));
  ar = await apply(good({ email: 'other@example.com' }), '10.9.9.9');
  ok('the address stays blocked even for a good application', ar.status === 429);

  console.log('\n— keeping the priority list —');
  const oldRow = (ext, channel, list) => pool.query(`INSERT INTO aybkk_inbox
      (channel, kind, direction, ext_id, sender_id, sender_name, text, sent_at, created_at, triage)
    VALUES ($1, $2, 'in', $3, $4, 'Old', 'old', now() - interval '91 days', now() - interval '91 days', $5)`,
    [channel, channel === 'apply' ? 'application' : 'dm', `old:${ext}`, `${ext}@example.com`,
      list ? { lane: 'hot', list, summary: `old ${list}`, reply: '' } : null]);
  await oldRow('old-en', 'apply', 'priority-en');
  await oldRow('old-zh', 'apply', 'gen3-zh');
  await oldRow('old-bare', 'apply', null);
  await oldRow('old-chat', 'line', null);
  await inbox.purge();
  const left = (await pool.query(`SELECT ext_id FROM aybkk_inbox WHERE ext_id LIKE 'old:%'`)).rows.map(r => r.ext_id);
  ok('after 90 days the purge keeps priority-list applications and deletes the rest',
    left.length === 1 && left[0] === 'old:old-en', JSON.stringify(left));

  await pool.query(`INSERT INTO aybkk_inbox (channel, kind, direction, ext_id, sender_id, sender_name, text, ref, sent_at, triage)
    VALUES ('apply', 'application', 'in', 'apply:anna-again', 'anna@example.de', 'Anna K', 'second try',
      'https://youtu.be/anna2', now(), $1)`, [{ lane: 'hot', list: 'priority-en', summary: 'second', reply: '' }]);
  const readList = async (qs, key = 'inbox-key') => {
    const r = await fetch(B + '/api/inbox/applications' + qs, { headers: key ? { 'x-inbox-key': key } : {} });
    return { status: r.status, body: await r.json() };
  };
  ok('the list needs the inbox key', (await readList('?list=priority-en', null)).status === 401 &&
    (await readList('?list=priority-en', 'wrong')).status === 401);
  ok('an unknown list → 400', (await readList('?list=nope')).status === 400 &&
    (await readList('?list=priority-en&list=gen3-zh')).status === 400);
  const pl = (await readList('?list=priority-en')).body;
  const places = (pl.applications || []).map(x => `${x.place}:${x.email}:${x.tries}`);
  ok('the priority list comes in the order people joined, one place per email, the 91-day-old one first',
    pl.list === 'priority-en' && pl.count === 3 &&
    places.join(',') === '1:old-en@example.com:1,2:anna@example.de:2,3:ben@example.de:1', places.join(','));
  const annaEntry = (pl.applications || [])[1] || {};
  ok('a second try keeps the first place and shows the latest answers', annaEntry.name === 'Anna K' &&
    annaEntry.text === 'second try' && annaEntry.video === 'https://youtu.be/anna2' && new Date(annaEntry.joined) < new Date(annaEntry.last));
  const zl = (await readList('?list=gen3-zh')).body;
  ok('the Gen #3 list holds only its own applications', zl.count > 0 &&
    zl.applications.every(x => !['anna@example.de', 'ben@example.de', 'old-en@example.com'].includes(x.email)) &&
    !zl.applications.some(x => x.email === 'old-zh@example.com'));

  console.log('\n— first-step leads (/start ladder) —');
  let lipN = 0;
  const lead = (body, ip = `10.1.${Math.floor(++lipN / 250)}.${lipN % 250}`, p = '/api/start/lead') => fetch(B + p, {
    method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Forwarded-For': ip },
    body: typeof body === 'string' ? body : JSON.stringify(body) });
  const goodLead = (over = {}) => ({ name: 'Nok', contact: 'Nok.Test@Example.com', goal: 'sleep', exp: 'some',
    when: 'weekday', lang: 'th', src: 'reel-sleep', consent: true, website: '', ...over });
  const leads = async () => (await pool.query(`SELECT * FROM aybkk_inbox WHERE channel='lead' ORDER BY id`)).rows;
  const lastAlert = () => alerts[alerts.length - 1] || '';
  let alertsAt = alerts.length;
  const aiAt = aiCalls.length;

  let lr = await lead(goodLead());
  let lt = await lr.text();
  await wait(100);
  let ld = await leads();
  ok('a good lead answers exactly {"ok":true} and is stored on channel lead, kind ladder', lr.status === 200 &&
    lt === '{"ok":true}' && ld.length === 1 && ld[0].kind === 'ladder' && ld[0].direction === 'in' &&
    /^lead:[0-9a-f-]{36}$/.test(ld[0].ext_id), `${lr.status} ${lt} ${ld.length}`);
  ok('one thread per normalised contact, named with the first name', ld[0].sender_id === 'nok.test@example.com' &&
    ld[0].sender_name === 'Nok');
  ok('marked hot with a summary and an empty reply, without an AI call', ld[0].triage && ld[0].triage.lane === 'hot' &&
    ld[0].triage.reply === '' && aiCalls.length === aiAt &&
    ld[0].triage.summary === 'First-step lead from reel-sleep: Better sleep, Some yoga, Weekdays before work. Reply by email, page in Thai.',
    JSON.stringify(ld[0].triage));
  ok('the text sums up answers, contact, src and language', ld[0].text === [
    'First-step lead from the /start page', 'Name: Nok', 'Email: nok.test@example.com', 'Goal: Better sleep',
    'Experience: Some yoga', 'Mornings: Weekdays before work', 'Source: reel-sleep', 'Page language: Thai'].join('\n'), ld[0].text);
  ok('one ping with src and answers only: no name, no contact', alerts.length === alertsAt + 1 &&
    lastAlert() === 'New first-step lead, src reel-sleep\nGoal: Better sleep. Experience: Some yoga. Mornings: Weekdays before work.\n' +
      'Wants a reply by email. Details: the inbox, channel "lead".' && !/nok|example|@/i.test(lastAlert()), lastAlert());
  ok('the ping time is saved', !!ld[0].alerted_at);
  ok('lead pings are counted apart from application pings, which are paused by now', await pinged() > 10 &&
    alerts.length === alertsAt + 1);
  ok('the lead limit per address is its own: an address blocked for applications can still send a lead',
    (await lead(goodLead({ contact: 'other.ip@example.com' }), '10.9.9.9')).status === 200);

  alertsAt = alerts.length;
  lr = await lead(goodLead({ name: '  Ivan\nP  ', contact: ' +7 912-345-67-89 ', lang: 'ru', src: '', goal: 'age',
    exp: 'aybkk', when: 'weekend' }));
  await wait(100);
  ld = await leads();
  let lrow = ld[ld.length - 1];
  ok('a WhatsApp number with +, spaces and dashes is keyed on its digits, and staff read it with the +', lr.status === 200 &&
    lrow.sender_id === '79123456789' && lrow.sender_name === 'Ivan P' && /\nWhatsApp: \+79123456789\n/.test(lrow.text) &&
    /^First-step lead from the \/start page\n/.test(lrow.text) && /\nSource: \(none\)\n/.test(lrow.text) &&
    /\nPage language: Russian$/.test(lrow.text) && /Practised at AYBKK/.test(lrow.text), lrow.text);
  ok('its ping says WhatsApp and carries no name or number', alerts.length === alertsAt + 1 &&
    /^New first-step lead, src \(none\)\n/.test(lastAlert()) && /Wants a reply by WhatsApp\./.test(lastAlert()) &&
    !/912|345|Ivan|\+7/.test(lastAlert()), lastAlert());
  for (const [contact, want, shown, why] of [['0812 3456', '08123456', '08123456', '8 digits'],
    ['123456789012345', '123456789012345', '123456789012345', '15 digits'], ['081-234-5678', '0812345678', '0812345678', 'dashes'],
    ['081 - 234 - 5678', '0812345678', '0812345678', 'spaced dashes'], ['081--2345678', '0812345678', '0812345678', 'a double dash'],
    ['+66 81 234  5679', '66812345679', '+66812345679', 'a double space'],
    ['+66\u00a081\u00a0234\u00a05680', '66812345680', '+66812345680', 'no-break spaces'],
    ['\u202a+66 81 234 5681\u202c', '66812345681', '+66812345681', 'invisible direction marks'],
    ['00 66 81 234 5682', '66812345682', '+66812345682', 'a 00 country prefix'],
    ['0044 7911 123456789', '447911123456789', '+447911123456789', '15 digits after a 00 prefix']]) {
    lr = await lead(goodLead({ contact }));
    ld = await leads();
    const last = ld[ld.length - 1];
    ok(`a number with ${why} is accepted`, lr.status === 200 && last.sender_id === want &&
      last.text.includes(`\nWhatsApp: ${shown}\n`), `${lr.status} ${last.sender_id} ${last.text.split('\n')[2]}`);
  }
  for (const [i, [mark, why]] of [['\u200c', 'zero-width non-joiner'], ['\u200d', 'zero-width joiner'], ['\u2060', 'word joiner'],
    ['\u00ad', 'soft hyphen'], ['\ufeff', 'byte order mark']].entries()) {
    lr = await lead(goodLead({ contact: `inv${mark}${i}@exam${mark}ple.com` }));
    ld = await leads();
    ok(`an email with a hidden ${why} is stored without it`, lr.status === 200 &&
      ld[ld.length - 1].sender_id === `inv${i}@example.com`, `${lr.status} ${JSON.stringify(ld[ld.length - 1].sender_id)}`);
  }
  lr = await lead(goodLead({ name: 'N'.repeat(60), contact: 'sixty@example.com' }));
  ok('a 60-character name is accepted', lr.status === 200);

  const nLead = (await leads()).length;
  const leadFails = async (body, field, name) => {
    const r = await lead(body), j = await r.json();
    ok(name, r.status === 400 && j.error === 'fields' && (j.fields || []).includes(field) && (await leads()).length === nLead,
      `${r.status} ${JSON.stringify(j)}`);
  };
  await leadFails(goodLead({ name: '   ' }), 'name', 'an empty name → 400, nothing stored');
  await leadFails(goodLead({ name: 'N'.repeat(61) }), 'name', 'a 61-character name → 400');
  await leadFails(goodLead({ name: ['Nok'] }), 'name', 'a name sent as an array → 400');
  const noName = goodLead(); delete noName.name;
  await leadFails(noName, 'name', 'no name → 400');
  await leadFails(goodLead({ contact: '' }), 'contact', 'no contact → 400');
  await leadFails(goodLead({ contact: 'nok@example' }), 'contact', 'a bad email → 400');
  await leadFails(goodLead({ contact: 'a'.repeat(189) + '@example.com' }), 'contact', 'an email over 200 characters → 400');
  await leadFails(goodLead({ contact: '1234 567' }), 'contact', 'a number with 7 digits → 400');
  await leadFails(goodLead({ contact: '1234567890123456' }), 'contact', 'a number with 16 digits → 400');
  await leadFails(goodLead({ contact: '(02) 123 4567' }), 'contact', 'brackets in a number → 400');
  await leadFails(goodLead({ contact: '081 234 5678 ext 2' }), 'contact', 'letters in a number → 400');
  await leadFails(goodLead({ contact: '-0812345678' }), 'contact', 'a number that starts with a dash → 400');
  await leadFails(goodLead({ contact: '00 1234 567' }), 'contact', '7 digits after a 00 prefix → 400');
  await leadFails(goodLead({ contact: '0081.234.5678' }), 'contact', 'dots in a number → 400');
  await leadFails(goodLead({ contact: '66+812345678' }), 'contact', 'a + inside a number → 400');
  await leadFails(goodLead({ contact: 12345678 }), 'contact', 'a number sent as a JSON number → 400');
  for (const [k, v] of [['goal', 'rich'], ['goal', 'Sleep'], ['goal', ['sleep']], ['goal', 'toString'], ['exp', 'expert'],
    ['exp', ''], ['when', 'night'], ['when', null], ['lang', 'de'], ['lang', 'EN']]) {
    await leadFails(goodLead({ [k]: v }), k, `${k} ${JSON.stringify(v)} is not one of the codes → 400`);
  }
  const noGoal = goodLead(); delete noGoal.goal;
  await leadFails(noGoal, 'goal', 'no goal → 400');
  await leadFails(goodLead({ src: 'Reel-Sleep' }), 'src', 'a src with capitals → 400');
  await leadFails(goodLead({ src: 'l.instagram.com' }), 'src', 'a src with dots → 400');
  await leadFails(goodLead({ src: 'x'.repeat(41) }), 'src', 'a 41-character src → 400');
  await leadFails(goodLead({ src: ['home'] }), 'src', 'a src sent as an array → 400');
  await leadFails(goodLead({ consent: false }), 'consent', 'consent false → 400');
  await leadFails(goodLead({ consent: 'true' }), 'consent', 'consent must be a real tick → 400');
  const noConsent = goodLead(); delete noConsent.consent;
  await leadFails(noConsent, 'consent', 'missing consent → 400');

  lr = await lead(goodLead({ name: '<script>alert(1)</script>', contact: 'call-me<b>@x' }));
  lt = await lr.text();
  ok('an error answer names fields only, never echoes input', lr.status === 400 &&
    lt === '{"error":"fields","fields":["contact"]}', lt);
  lr = await lead('{"name":"<b>Nok</b>",');
  lt = await lr.text();
  ok('broken JSON → 400 with no echo', lr.status === 400 && !/Nok/.test(lt), lt);

  alertsAt = alerts.length;
  lr = await lead(goodLead({ website: 'http://spam.example', contact: 'hp@example.com' }));
  lt = await lr.text();
  await wait(50);
  ok('a filled honeypot is answered as ok but stores and pings nothing', lr.status === 200 && lt === '{"ok":true}' &&
    (await leads()).length === nLead && alerts.length === alertsAt);

  const bigLead = JSON.stringify(goodLead({ contact: 'big@example.com', filler: 'x'.repeat(9 * 1024) }));
  for (const [i, p] of ['/api/start/lead', '/api/start/lead/', '/API/Start/Lead', '/Api/START/lead/'].entries()) {
    lr = await lead(bigLead, `10.2.0.${i}`, p);
    ok(`a body over 8 KB at ${p} → 413, nothing stored`, lr.status === 413 && (await leads()).length === nLead, String(lr.status));
  }
  lr = await fetch(B + '/api/start/lead', { method: 'POST', duplex: 'half',
    headers: { 'Content-Type': 'application/json', 'X-Forwarded-For': '10.2.0.9' },
    body: new ReadableStream({ start(c) { c.enqueue(new TextEncoder().encode(bigLead)); c.close(); } }) });
  ok('a body over 8 KB sent in chunks → 413', lr.status === 413 && (await leads()).length === nLead, String(lr.status));
  lr = await lead(goodLead({ contact: 'fits@example.com', filler: 'x'.repeat(7 * 1024) }), '10.2.0.10', '/API/start/LEAD/');
  ok('a body under 8 KB at another spelling of the path is read and saved', lr.status === 200 &&
    (await leads()).some(x => x.sender_id === 'fits@example.com'), String(lr.status));

  for (let i = 0; i < 3; i++) await lead(goodLead({ contact: 'same.lead@example.com', name: `S${i}` }));
  lr = await lead(goodLead({ contact: 'SAME.lead@example.com', name: 'S3' }));
  ok('a 4th lead from one email in a day → 429', lr.status === 429 &&
    (await leads()).filter(x => x.sender_id === 'same.lead@example.com').length === 3, String(lr.status));
  for (const c of ['+66 81 111 2222', '66-81-111-2222', '0066811112222']) await lead(goodLead({ contact: c }));
  lr = await lead(goodLead({ contact: '+66 811 112 222' }));
  ok('a 4th lead from one WhatsApp number, with or without + or 00 → 429', lr.status === 429 &&
    (await leads()).filter(x => x.sender_id === '66811112222').length === 3, String(lr.status));

  // Requests that arrive at the same moment must not all read the same old count.
  const together = async (n, over) => (await Promise.all(Array.from({ length: n }, (_, i) => lead(goodLead(over(i))))))
    .map(r => r.status);
  let st = await together(12, () => ({ contact: 'burst.same@example.com' }));
  ok('12 leads at once from one email: 3 saved, the rest 429', st.filter(x => x === 200).length === 3 &&
    st.filter(x => x === 429).length === 9 && (await leads()).filter(x => x.sender_id === 'burst.same@example.com').length === 3,
    st.join(','));

  const lstat = [];
  for (let i = 0; i < 11; i++) lstat.push((await lead({}, '10.3.3.3')).status);
  ok('10 tries an hour from one address, valid or not, then 429', lstat.slice(0, 10).every(s => s === 400) &&
    lstat[10] === 429, lstat.join(','));
  ok('the address stays blocked even for a good lead', (await lead(goodLead({ contact: 'ip@example.com' }), '10.3.3.3')).status === 429 &&
    !(await leads()).some(x => x.sender_id === 'ip@example.com'));

  const seedLeads = (count, alerted) => pool.query(`INSERT INTO aybkk_inbox
      (channel, kind, direction, ext_id, sender_id, sender_name, text, sent_at, alerted_at)
    SELECT 'lead', 'ladder', 'in', 'lead:seed-' || $1 || '-' || g, 'seed-' || $1 || '-' || g || '@example.com',
      'Seed', 'seed', now(), CASE WHEN $2 THEN now() END FROM generate_series(1, $3::int) g`,
    [crypto.randomUUID(), alerted, count]);
  const leadPinged = async () => (await pool.query(`SELECT count(*)::int AS c FROM aybkk_inbox
    WHERE channel='lead' AND alerted_at > now() - interval '1 hour'`)).rows[0].c;
  // Start the hour's ping count from zero, then fill it to the cap.
  await pool.query(`UPDATE aybkk_inbox SET alerted_at = alerted_at - interval '2 hours' WHERE channel='lead' AND alerted_at IS NOT NULL`);
  await seedLeads(10 - await leadPinged(), true);
  alertsAt = alerts.length;
  lr = await lead(goodLead({ contact: 'lp1@example.com' }));
  await wait(100);
  ok('after 10 lead pings in an hour, one note says pings pause', lr.status === 200 && alerts.length === alertsAt + 1 &&
    /^More first-step leads this hour\. Pings pause/.test(lastAlert()), lastAlert());
  lr = await lead(goodLead({ contact: 'lp2@example.com' }));
  await wait(100);
  ok('then leads are still saved, with no ping', lr.status === 200 && alerts.length === alertsAt + 1 &&
    (await leads()).some(x => x.sender_id === 'lp2@example.com'));

  await pool.query(`UPDATE aybkk_inbox SET alerted_at = alerted_at - interval '2 hours' WHERE channel='lead' AND alerted_at IS NOT NULL`);
  alertsAt = alerts.length;
  st = await together(15, i => ({ contact: `burst${i}@example.com` }));
  await wait(200);
  const burstAlerts = alerts.slice(alertsAt);
  ok('15 leads at once: all saved, 10 pings and one pause note', st.every(x => x === 200) && burstAlerts.length === 11 &&
    burstAlerts.filter(a => /^More first-step leads this hour/.test(a)).length === 1 && await leadPinged() === 11,
    `${st.join(',')} | ${burstAlerts.length} alerts, ${await leadPinged()} marked`);

  const failing = express();
  failing.use((req, res, next) => LEAD_PATH_RE.test(req.path) ? next() : jsonBody(req, res, next));
  mountInbox(failing, { pgPool: pool, ai: fakeAi, notify: async () => false });
  const srv3 = failing.listen(0);
  await pool.query(`UPDATE aybkk_inbox SET alerted_at = alerted_at - interval '2 hours' WHERE channel='lead' AND alerted_at IS NOT NULL`);
  lr = await fetch(`http://127.0.0.1:${srv3.address().port}/api/start/lead`, { method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Forwarded-For': '10.4.0.1' },
    body: JSON.stringify(goodLead({ contact: 'noping@example.com' })) });
  await wait(150);
  ok('a ping that did not go out leaves the lead unmarked', lr.status === 200 &&
    (await leads()).find(x => x.sender_id === 'noping@example.com')?.alerted_at === null && await leadPinged() === 0);
  srv3.close();

  const leadHour = async () => (await pool.query(`SELECT count(*)::int AS c FROM aybkk_inbox
    WHERE channel='lead' AND created_at > now() - interval '1 hour'`)).rows[0].c;
  await seedLeads(97 - await leadHour(), false);
  st = await together(10, i => ({ contact: `hour${i}@example.com` }));
  ok('10 leads at once with 97 saved this hour: 3 saved, the rest 429', st.filter(x => x === 200).length === 3 &&
    st.filter(x => x === 429).length === 7 && await leadHour() === 100, `${st.join(',')} ${await leadHour()}`);
  lr = await lead(goodLead({ contact: 'late.lead@example.com' }));
  ok('100 leads saved in an hour from everywhere, then 429', lr.status === 429 &&
    !(await leads()).some(x => x.sender_id === 'late.lead@example.com'), String(lr.status));

  res = await readInbox();
  const lth = (res.body.threads || []).find(x => x.channel === 'lead' && x.sender === 'nok.test@example.com');
  ok('leads show in GET /api/inbox as hot threads', lth && lth.name === 'Nok' && lth.sorted && lth.sorted.lane === 'hot' &&
    lth.alerted === true && /Better sleep/.test(lth.messages[0].text));

  await oldRow('old-lead', 'lead', null);
  await inbox.purge();
  ok('leads follow the 90-day purge', !(await pool.query(`SELECT 1 FROM aybkk_inbox WHERE ext_id='old:old-lead'`)).rows.length &&
    (await leads()).length > 0);

  console.log('\n-- a practice video sent by chat instead of a link --');
  // Age every application by a day, so the hour, day and ping limits above start over.
  await pool.query(`UPDATE aybkk_inbox SET created_at = created_at - interval '25 hours',
    alerted_at = alerted_at - interval '25 hours' WHERE channel='apply'`);
  ok('a link application says so in its summary and its ping', /, video by link\.$/.test(ap[0].triage.summary) &&
    ap[0].triage.video_by === 'link' && /Call in Chinese\. Video: link\.\n/.test(ping), ap[0].triage.summary);
  const vn = (await applied()).length;
  const refused = async (body, status, field, name) => {
    const r = await apply(body), j = await r.json();
    ok(name, r.status === status && (j.fields || []).includes(field) && (await applied()).length === vn,
      `${r.status} ${JSON.stringify(j)}`);
  };
  await refused(good({ video_by: 'link', video: 'http://youtu.be/abc' }), 400, 'video', 'a link chosen: still https only → 400');
  await refused(good({ video_by: 'link', video: '' }), 400, 'video', 'a link chosen and none given → 400');
  await refused(good({ video_by: 'link', video: 'my video is on my phone' }), 400, 'video', 'a link chosen and only words given → 400');
  await refused(good({ video_by: 'email', video: '' }), 400, 'video_by', 'an unknown video option → 400');
  await refused(good({ video_by: 'Chat', video: '' }), 400, 'video_by', 'a video option in another case → 400');
  await refused(good({ video_by: 'chat', video: '', primary: 'not_yet' }), 422, 'primary', 'a video by chat still needs a yes on the bar → 422');
  await refused(good({ video_by: 'chat', video: '', why: 'x'.repeat(2001) }), 400, 'why', 'a video by chat keeps the length limits → 400');
  await refused(good({ video_by: 'chat', video: '', consent: false }), 400, 'consent', 'a video by chat still needs the consent tick → 400');
  const vb = alerts.length;
  ar = await apply(good({ email: 'bot@example.com', video_by: 'chat', video: '', website: 'x' }));
  await wait(50);
  ok('a filled honeypot with a video by chat looks accepted and stores nothing', ar.status === 200 &&
    (await applied()).length === vn && alerts.length === vb);

  ar = await apply(good({ email: 'Wang@Example.com', name: '王小明', video_by: 'chat', video: 'on my phone, sending soon' }));
  aj = await ar.json();
  await wait(100);
  ap = await applied();
  const wang = ap[ap.length - 1];
  ok('a video by WeChat needs no link: stored with no ref and the option kept', ar.status === 200 && aj.ok === true &&
    ap.length === vn + 1 && wang.sender_id === 'wang@example.com' && wang.ref === null && wang.triage.video_by === 'chat',
    `${ar.status} ${JSON.stringify(aj)} ${wang.ref} ${JSON.stringify(wang.triage)}`);
  ok('its text says the video comes on WeChat, and a typed video answer is left out',
    /\nPractice video: will send on WeChat \(aybkkwechat\)\n/.test(wang.text) && !/on my phone/.test(wang.text) &&
    !/Practice video:\n/.test(wang.text), wang.text);
  ok('its summary says the video comes on WeChat', /, video to come on WeChat\.$/.test(wang.triage.summary), wang.triage.summary);
  const wangPing = alerts[alerts.length - 1] || '';
  ok('its ping says video on WeChat, with no name or contact', alerts.length === vb + 1 &&
    /All 30 days: yes\. Call in Chinese\. Video: will come on WeChat\.\n/.test(wangPing) &&
    !/王小明|example\.com|mei123/.test(wangPing), wangPing);

  const anaChat = good({ list: 'priority-en', email: 'ana@example.com', name: 'Ana Example', country: 'Portugal',
    call_lang: 'en', video_by: 'chat', video: '' });
  delete anaChat.dates;
  ar = await apply(anaChat);
  await wait(100);
  ap = await applied();
  const ana = ap[ap.length - 1];
  const anaPing = alerts[alerts.length - 1] || '';
  ok('on the English list a video by chat comes on LINE or WeChat', ar.status === 200 && ana.sender_id === 'ana@example.com' &&
    ana.ref === null && ana.triage.video_by === 'chat' &&
    /\nPractice video: will send on LINE \(@aybkk\) or WeChat \(aybkkwechat\)\n/.test(ana.text) &&
    /, video to come on LINE or WeChat\.$/.test(ana.triage.summary) &&
    /Call in English\. Video: will come on LINE or WeChat\.\n/.test(anaPing) && !/Ana/.test(anaPing), `${ana.text}\n${anaPing}`);
  ar = await apply(good({ email: 'li.link@example.com', video_by: 'link', video: 'https://youtu.be/li-link' }));
  ap = await applied();
  ok('a link chosen in so many words is stored as before', ar.status === 200 &&
    ap[ap.length - 1].ref === 'https://youtu.be/li-link' && ap[ap.length - 1].triage.video_by === 'link' &&
    /Practice video:\nhttps:\/\/youtu.be\/li-link/.test(ap[ap.length - 1].text));

  const zl2 = (await readList('?list=gen3-zh')).body;
  const zWang = zl2.applications.find(x => x.email === 'wang@example.com') || {};
  const zMei = zl2.applications.find(x => x.email === 'mei@example.com') || {};
  ok('the Gen #3 list shows the chosen option: no link for WeChat, the link for a link',
    zWang.video === null && zWang.video_by === 'chat' && /will send on WeChat/.test(zWang.text) &&
    zMei.video === 'https://youtu.be/abc123' && zMei.video_by === 'link', JSON.stringify([zWang.video, zWang.video_by, zMei.video_by]));
  const pl2 = (await readList('?list=priority-en')).body;
  const pAna = pl2.applications.find(x => x.email === 'ana@example.com') || {};
  const pAnna = pl2.applications.find(x => x.email === 'anna@example.de') || {};
  ok('the English list shows it too, and a row saved before the option reads as a link',
    pAna.video === null && pAna.video_by === 'chat' && pAna.place === pl2.count &&
    pAnna.video === 'https://youtu.be/anna2' && pAnna.video_by === 'link', JSON.stringify([pAna, pAnna.video_by]));
  res = await readInbox();
  const wth = (res.body.threads || []).find(x => x.channel === 'apply' && x.sender === 'wang@example.com');
  ok('the WeChat application shows in GET /api/inbox, hot, with no link', wth && wth.sorted && wth.sorted.lane === 'hot' &&
    wth.sorted.video_by === 'chat' && wth.messages[0].ref === null);
  ar = await apply(good({ email: 'li.link@example.com', video_by: 'chat', video: '' }));
  const zLi = ((await readList('?list=gen3-zh')).body.applications.find(x => x.email === 'li.link@example.com')) || {};
  ok('a later try with the video by chat keeps the earlier link in the list', ar.status === 200 && zLi.tries === 2 &&
    zLi.video === 'https://youtu.be/li-link' && zLi.video_by === 'chat' && /will send on WeChat/.test(zLi.text),
    JSON.stringify(zLi).slice(0, 300));
  ar = await apply(good({ email: 'li.link@example.com', video_by: 'link', video: 'https://youtu.be/li-new' }));
  const zLi2 = ((await readList('?list=gen3-zh')).body.applications.find(x => x.email === 'li.link@example.com')) || {};
  ok('and a newer link still replaces it', ar.status === 200 && zLi2.tries === 3 && zLi2.video === 'https://youtu.be/li-new' &&
    zLi2.video_by === 'link', JSON.stringify(zLi2).slice(0, 200));

  console.log('\n-- where an application came from, and real fit --');
  await pool.query(`UPDATE aybkk_inbox SET created_at = created_at - interval '25 hours',
    alerted_at = alerted_at - interval '25 hours' WHERE channel='apply'`);
  ok('the real fit rule is one named constant', JSON.stringify(REAL_FIT) === JSON.stringify({ primary: 'yes', rooms: 'yes', dates: 'yes', mornings: 4, years: 2 }));
  const fm = f => JSON.stringify({ fit: f.fit, miss: f.miss });
  ok('..."not sure" on the dates is not real fit; a list that does not ask the dates skips it',
    fm(realFit({ primary: 'yes', rooms: 'yes', dates: 'not_sure', mornings: 7, years: 9 })) === '{"fit":false,"miss":["dates"]}'
    && fm(realFit({ primary: 'yes', rooms: 'yes', mornings: 4, years: 2 })) === '{"fit":true,"miss":[]}');
  const rf = realFit({ primary: 'yes', rooms: 'yes', mornings: 4, years: 2, why: 'not read', email: 'x@example.com' });
  ok('...it keeps the answers it read and names the rule, nothing else', JSON.stringify(rf.parts) === '{"primary":"yes","rooms":"yes","mornings":4,"years":2}'
    && rf.rule === REAL_FIT_ID && /^r[0-9a-f]{8}$/.test(REAL_FIT_ID), JSON.stringify(rf));
  let evAt = (await pool.query('SELECT coalesce(max(id), 0)::int AS m FROM bkk_start_events')).rows[0].m;
  const newEvents = async () => {
    const r = (await pool.query('SELECT id, page, kind, src, tag, lang FROM bkk_start_events WHERE id > $1 ORDER BY id', [evAt])).rows;
    if (r.length) evAt = r[r.length - 1].id;
    return r.map(({ id, ...e }) => e);
  };
  const lastApp = async () => { const a = await applied(); return a[a.length - 1]; };
  const evStr = e => e.map(x => `${x.page}/${x.kind}/${x.src}/${x.tag}/${x.lang}`).join(' ');

  ar = await apply(good({ email: 'wang.fit@example.com', name: '王小明', src: 'WX-Test', for: 'teacher', teaching: 'no', teach: '',
    video_by: 'chat', video: '' }));
  let fr = await lastApp();
  ok('a fit application keeps where it came from and its headline, cleaned', ar.status === 200 && fr.sender_id === 'wang.fit@example.com'
    && fr.triage.src === 'wx-test' && fr.triage.for === 'teacher', JSON.stringify(fr.triage));
  ok('...real fit is worked out at save time: teaching no and a video by chat are still fit',
    fr.triage.fit === true && JSON.stringify(fr.triage.fit_miss) === '[]', JSON.stringify(fr.triage));
  ok('...the row text says it', /\nReal fit: yes\nCame from: wx-test, headline: teacher$/.test(fr.text), fr.text.slice(-80));
  let ev = await newEvents();
  ok('...and two anonymous counts are written: sent and fit, with page, src and tag', evStr(ev) ===
    'in-depth-zh/sent/wx-test/teacher/zh in-depth-zh/fit/wx-test/teacher/zh', evStr(ev));

  ar = await apply(good({ email: 'ana.unsure@example.com', name: 'Ana Example', dates: 'not_sure', mornings: 3, years: '1', src: 'reel-x', for: 'room' }));
  fr = await lastApp();
  ok('not sure of the dates, 3 mornings, 1 year: saved, not real fit, each part named', ar.status === 200 && fr.triage.fit === false
    && JSON.stringify(fr.triage.fit_miss) === '["dates","mornings","years"]'
    && /\nReal fit: no \(all 30 days: not sure; mornings a week 3, needs 4 or more; years of Ashtanga 1, needs 2 or more\)\n/.test(fr.text),
    JSON.stringify(fr.triage));
  ev = await newEvents();
  ok('...it counts as sent, not as fit', evStr(ev) === 'in-depth-zh/sent/reel-x/room/zh', evStr(ev));

  const enFit = good({ list: 'priority-en', email: 'ana.en@example.com', name: 'Ana Example', country: 'Portugal', call_lang: 'en',
    mornings: '4', years: '2', src: 'reel-en', for: 'practice' });
  delete enFit.dates;
  ar = await apply(enFit);
  fr = await lastApp();
  ev = await newEvents();
  ok('the English list: 4 mornings and 2 years are just enough, and there is no dates question to fail', ar.status === 200
    && fr.triage.fit === true && evStr(ev) === 'in-depth-en/sent/reel-en/practice/en in-depth-en/fit/reel-en/practice/en', evStr(ev));
  ar = await apply({ ...enFit, email: 'ana.en2@example.com', years: '1', src: undefined, for: undefined });
  fr = await lastApp();
  ev = await newEvents();
  ok('...1 year is not; no src and no for are kept as none', ar.status === 200 && fr.triage.fit === false
    && JSON.stringify(fr.triage.fit_miss) === '["years"]' && fr.triage.src === null && fr.triage.for === null
    && /\nCame from: \(no src\), headline: \(no for\)$/.test(fr.text) && evStr(ev) === 'in-depth-en/sent/null/null/en', `${evStr(ev)} ${fr.text.slice(-60)}`);

  ar = await apply(good({ email: 'odd.src@example.com', src: ['wx-test'], for: 42 }));
  fr = await lastApp();
  ev = await newEvents();
  ok('a src or for that is not text is dropped, never a reason to refuse', ar.status === 200 && fr.sender_id === 'odd.src@example.com'
    && fr.triage.src === null && fr.triage.for === null && evStr(ev) === 'in-depth-zh/sent/null/null/zh in-depth-zh/fit/null/null/zh', evStr(ev));
  ar = await apply(good({ email: 'long.src@example.com', src: 'Reel X!! ' + 'a'.repeat(60), for: 'Teacher' }));
  fr = await lastApp();
  await newEvents();
  ok('...a long or odd one is cleaned to [a-z0-9_-], 40 at most', ar.status === 200 && fr.triage.src === 'reelx' + 'a'.repeat(35)
    && fr.triage.for === 'teacher', JSON.stringify(fr.triage));

  const n2 = (await applied()).length;
  for (const [body, want] of [[good({ email: 'no1@example.com', primary: 'not_yet', src: 'wx-test' }), 422],
    [good({ email: 'no2@example.com', dates: 'no', src: 'wx-test' }), 422], [good({ email: 'bad', src: 'wx-test' }), 400]]) {
    ar = await apply(body);
    ok(`a refused application (${ar.status}) counts nothing`, ar.status === want && (await newEvents()).length === 0 && (await applied()).length === n2);
  }
  ar = await apply(good({ email: 'bot2@example.com', website: 'x', src: 'wx-test' }));
  ok('a filled honeypot counts nothing', ar.status === 200 && (await newEvents()).length === 0 && (await applied()).length === n2);

  const zl3 = (await readList('?list=gen3-zh')).body;
  const zFit = zl3.applications.find(x => x.email === 'wang.fit@example.com') || {};
  const zNo = zl3.applications.find(x => x.email === 'ana.unsure@example.com') || {};
  ok('the list shows src, for and real fit with what failed', zFit.src === 'wx-test' && zFit.for === 'teacher' && zFit.fit === true
    && JSON.stringify(zFit.fit_miss) === '[]' && zNo.src === 'reel-x' && zNo.for === 'room' && zNo.fit === false
    && JSON.stringify(zNo.fit_miss) === '["dates","mornings","years"]', JSON.stringify([zFit, zNo]).slice(0, 400));
  const pOld = ((await readList('?list=priority-en')).body.applications.find(x => x.email === 'old-en@example.com')) || {};
  ok('...a row saved before real fit existed reads as unknown, with no src or for', pOld.place === 1 && pOld.fit === null
    && JSON.stringify(pOld.fit_miss) === '[]' && pOld.src === null && pOld.for === null, JSON.stringify(pOld).slice(0, 300));
  ar = await apply(good({ email: 'ana.unsure@example.com', name: 'Ana Example', src: 'wx-other', for: 'practice' }));
  ev = await newEvents();
  const zNo2 = ((await readList('?list=gen3-zh')).body.applications.find(x => x.email === 'ana.unsure@example.com')) || {};
  ok('a second try shows its own real fit; where the person first came from stays', ar.status === 200 && zNo2.tries === 2
    && zNo2.fit === true && zNo2.src === 'reel-x' && zNo2.for === 'room', JSON.stringify(zNo2).slice(0, 300));
  // The weekly counts are people: a second try is not sent again, and its first real fit counts once.
  ok('...it counts fit only, not a second sent', evStr(ev) === 'in-depth-zh/fit/wx-other/practice/zh', evStr(ev));
  ar = await apply(good({ email: 'ana.unsure@example.com', name: 'Ana Example', src: 'wx-other', for: 'practice' }));
  ok('...a third try (its answer lost on the phone, sent again) counts nothing new', ar.status === 200 && (await newEvents()).length === 0);
  // A day later (3 tries a day per email), the same person on the other list.
  await pool.query(`UPDATE aybkk_inbox SET created_at = created_at - interval '25 hours' WHERE sender_id = 'ana.unsure@example.com'`);
  ar = await apply(good({ email: 'ana.unsure@example.com', list: 'priority-en', call_lang: 'en', dates: undefined, src: 'reel-en' }));
  ev = await newEvents();
  ok('...the same person on the other list is a new sent there', ar.status === 200
    && evStr(ev) === 'in-depth-en/sent/reel-en/null/en in-depth-en/fit/reel-en/null/en', evStr(ev));
  const evRow = (await pool.query(`SELECT ch, created_at = date_trunc('day', now() AT TIME ZONE 'Asia/Bangkok') AT TIME ZONE 'Asia/Bangkok' AS day
    FROM bkk_start_events WHERE kind IN ('sent', 'fit') ORDER BY id DESC LIMIT 2`)).rows;
  ok('sent and fit rows name the rule and keep only the Bangkok day', evRow.length === 2 && evRow.every(r => r.ch === REAL_FIT_ID && r.day === true),
    JSON.stringify(evRow));
  fr = (await applied()).filter(x => x.sender_id === 'ana.unsure@example.com').pop();
  ok('...and the application keeps the answers fit was worked out from, and the rule', JSON.stringify(fr.triage.fit_parts)
    === '{"rooms":"yes","years":6,"primary":"yes","mornings":6}' && fr.triage.fit_rule === REAL_FIT_ID, JSON.stringify(fr.triage));

  ar = await apply(good({ email: 'contact.src@example.com', src: 'dm-ana@example.com', for: 'nobody' }));
  fr = await lastApp();
  ev = await newEvents();
  ok('a src that looks like an email is dropped, and a for that is not a headline', ar.status === 200 && fr.triage.src === null
    && fr.triage.for === null && evStr(ev) === 'in-depth-zh/sent/null/null/zh in-depth-zh/fit/null/null/zh', evStr(ev));
  ar = await apply(good({ email: 'phone.src@example.com', src: 'wa-66 81 234 5678' }));
  fr = await lastApp();
  await newEvents();
  ok('...a src with a phone number in it too', ar.status === 200 && fr.triage.src === null, JSON.stringify(fr.triage));

  const evCount = async () => (await pool.query('SELECT count(*)::int AS n FROM bkk_start_events')).rows[0].n;
  const evN = await evCount();
  await pool.query(`UPDATE aybkk_inbox SET created_at = now() - interval '91 days' WHERE sender_id = 'wang.fit@example.com'`);
  await inbox.purge();
  ok('the 90-day purge deletes the application and leaves its anonymous counts', (await applied()).every(x => x.sender_id !== 'wang.fit@example.com')
    && await evCount() === evN);

  await pool.query('ALTER TABLE bkk_start_events RENAME TO bkk_start_events_away');
  ar = await apply(good({ email: 'no.table@example.com', src: 'wx-test' }));
  ok('with no count table the application is still saved', ar.status === 200 && (await lastApp()).sender_id === 'no.table@example.com');
  await pool.query('ALTER TABLE bkk_start_events_away RENAME TO bkk_start_events');

  const bare = express();
  mountInbox(bare, {});
  const srv2 = bare.listen(0);
  ar = await fetch(`http://127.0.0.1:${srv2.address().port}/api/in-depth/apply`, { method: 'POST',
    headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(good()) });
  ok('with no database the form answers 503', ar.status === 503);
  ar = await fetch(`http://127.0.0.1:${srv2.address().port}/api/start/lead`, { method: 'POST',
    headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(goodLead()) });
  ok('with no database the first-step form answers 503', ar.status === 503);
  srv2.close();

  srv.close();
  await pool.end();
  console.log(`\n${PASS} passed, ${FAIL} failed`);
  process.exit(FAIL ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
