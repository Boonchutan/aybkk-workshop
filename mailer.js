// mailer.js — transactional email for AYBKK.
//
// Two rules, both learned the hard way elsewhere in this repo:
//
// 1. Inert without credentials. The shala must be able to sell a pass and book a
//    class whether or not mail is configured, exactly as payments fall back to a
//    link when the gateway keys are missing.
// 2. Never throw. A send failure is logged and swallowed. Nothing a mail server
//    does should be able to fail a student's booking.
//
// Provider is Resend over plain fetch — no dependency, same shape as the
// Telegram notifier in shop-api.js. MAIL_DRY_RUN=1 records to an in-memory
// outbox instead of sending, which is how the tests inspect what would go out.

const RESEND_ENDPOINT = 'https://api.resend.com/emails';

const outbox = [];                       // dry-run only; never grows in production

function mailStatus() {
  const key = String(process.env.RESEND_API_KEY || '').trim();
  const from = String(process.env.MAIL_FROM || '').trim();
  if (String(process.env.MAIL_DRY_RUN || '') === '1') return { mode: 'dry-run' };
  const missing = [];
  if (!key) missing.push('RESEND_API_KEY');
  if (!from) missing.push('MAIL_FROM');
  return missing.length ? { mode: 'none', missing } : { mode: 'resend' };
}

async function sendMail({ to, subject, html, text, tag }) {
  const st = mailStatus();
  if (!to || !subject) return { sent: false, reason: 'missing recipient or subject' };

  if (st.mode === 'dry-run') {
    outbox.push({ to, subject, html, text, tag, at: new Date().toISOString() });
    return { sent: true, dryRun: true };
  }
  if (st.mode !== 'resend') {
    console.log(`[mail] not configured (${(st.missing || []).join(', ')}) — would send "${subject}" to ${to}`);
    return { sent: false, reason: 'not configured' };
  }

  try {
    const r = await fetch(RESEND_ENDPOINT, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${process.env.RESEND_API_KEY}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        from: process.env.MAIL_FROM,
        to: [to],
        subject,
        html,
        text,                                  // Thai and CJK inboxes dislike HTML-only
        ...(process.env.MAIL_REPLY_TO ? { reply_to: [process.env.MAIL_REPLY_TO] } : {}),
      }),
    });
    if (!r.ok) {
      const body = await r.text().catch(() => '');
      console.error(`[mail] ${tag || 'send'} failed ${r.status}: ${body.slice(0, 200)}`);
      return { sent: false, reason: `http ${r.status}` };
    }
    return { sent: true };
  } catch (e) {
    console.error(`[mail] ${tag || 'send'} threw: ${e.message}`);
    return { sent: false, reason: e.message };
  }
}

// ── templates ───────────────────────────────────────────────────────────────
// Keyed by language so adding Thai/Chinese/Russian is data, not code. English
// is the fallback for any language we do not have yet.

const baht = n => '฿' + Number(n || 0).toLocaleString('en-US');
// 'YYYY-MM-DD' as "Mon 7 Dec 2026".
const day = d => new Date(`${d}T12:00:00Z`).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }).replace(',', '');
const esc = s => String(s ?? '').replace(/[&<>"]/g,
  c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function shell(bodyHtml) {
  return `<div style="font-family:-apple-system,'Helvetica Neue',sans-serif;
    max-width:520px;margin:0 auto;color:#17121a;line-height:1.6">
    <div style="background:#17121a;color:#fdf7fa;padding:22px;text-align:center;border-radius:8px 8px 0 0">
      <div style="font-size:28px;letter-spacing:.06em">AYBKK</div>
      <div style="font-size:13px;color:#f0d6e3;margin-top:4px">Ashtanga Yoga Center of Bangkok</div>
    </div>
    <div style="border:1px solid #eadfe6;border-top:none;border-radius:0 0 8px 8px;padding:22px">
      ${bodyHtml}
    </div>
    <p style="color:#8b7f90;font-size:12px;text-align:center;margin-top:14px">
      S31 Hotel, Sukhumvit 31, Bangkok</p>
  </div>`;
}

const TEMPLATES = {
  receipt: {
    // cls: the class a drop-in was bought for, { name, when, booked } in
    // Bangkok time. booked false: the class was cancelled or over by the time
    // the payment came through, so the student must not travel to it.
    // agreement: { version, link } once the student agreement is on and this profile signed it.
    // starts: { from, until, pack } when the purchase set the pass's dates (the birthday code; pack: a class pack
    // set them, and using it up sooner starts the month sooner); promo: { code, pct }.
    // queued: the month waits behind a pass the student holds that has not started yet (the birthday code).
    en: ({ name, product, amount, base, fee, vat, refno, link, cls, agreement, starts, queued, promo }) => ({
      subject: `Your AYBKK pass — ${product}`,
      text: [
        `Hello ${name},`, '',
        starts ? `Your ${product} runs from ${day(starts.from)} to ${day(starts.until)}.`
          : queued ? `Your ${product} starts the day after the pass you hold now ends. That pass starts at your first class.` : `Your ${product} is active.`,
        ...(starts && starts.pack ? ['If you use up your class pack before then, it can start sooner, on the day after your last class.'] : []),
        ...(promo ? [`Birthday code ${promo.code}: ${promo.pct}% off. Thank you for celebrating with us.`] : []),
        ...(cls ? [cls.booked ? `You are booked into ${cls.name}, ${cls.when} (Bangkok time).`
          : `We could not book ${cls.name}, ${cls.when} (Bangkok time). Your ${product} is kept for another class, and the shala will contact you.`] : []),
        `Paid ${baht(amount)} (${baht(base)} + ${baht(fee)} online transaction fee + ${baht(vat)} VAT 7%).`,
        `Reference ${refno}.`, '',
        `Book your classes here: ${link}`,
        'That link signs you in once. If you ever lose your place, use',
        '"Email me a link" on the booking page and we will send a new one.', '',
        ...(agreement ? [`You agreed to the AYBKK student agreement (${agreement.version}): ${agreement.link}`,
          'If someone else bought this for you, please read it before class.', ''] : []),
        'See you in the shala.',
      ].join('\n'),
      html: shell(`
        <p>Hello ${esc(name)},</p>
        <p>${starts ? `Your <b>${esc(product)}</b> runs from <b>${esc(day(starts.from))}</b> to <b>${esc(day(starts.until))}</b>.`
          : queued ? `Your <b>${esc(product)}</b> starts the day after the pass you hold now ends. That pass starts at your first class.`
          : `Your <b>${esc(product)}</b> is active.`}${starts && starts.pack
          ? ' If you use up your class pack before then, it can start sooner, on the day after your last class.' : ''}</p>
        ${promo ? `<p>Birthday code <b>${esc(promo.code)}</b>: ${esc(promo.pct)}% off. Thank you for celebrating with us.</p>` : ''}
        ${cls ? (cls.booked ? `<p>You are booked into <b>${esc(cls.name)}</b>, ${esc(cls.when)} (Bangkok time).</p>`
          : `<p>We could not book <b>${esc(cls.name)}</b>, ${esc(cls.when)} (Bangkok time). Your ${esc(product)}
             is kept for another class, and the shala will contact you.</p>`) : ''}
        <table style="width:100%;font-size:14px;margin:16px 0">
          <tr><td style="color:#6b5d70">Package</td><td align="right">${esc(product)}</td></tr>
          <tr><td style="color:#6b5d70">Price</td><td align="right">${baht(base)}</td></tr>
          <tr><td style="color:#6b5d70">Online transaction fee</td><td align="right">${baht(fee)}</td></tr>
          <tr><td style="color:#6b5d70">VAT 7%</td><td align="right">${baht(vat)}</td></tr>
          <tr><td style="padding-top:8px"><b>Paid</b></td>
              <td align="right" style="padding-top:8px"><b>${baht(amount)}</b></td></tr>
          <tr><td style="color:#6b5d70">Reference</td><td align="right">${esc(refno)}</td></tr>
        </table>
        <p style="text-align:center;margin:22px 0">
          <a href="${esc(link)}" style="background:#5c2160;color:#fdf7fa;text-decoration:none;
             padding:12px 26px;border-radius:8px;display:inline-block;font-weight:600">Book a class</a></p>
        <p style="font-size:13px;color:#6b5d70">That button signs you in once, on any phone.
        If you ever lose your place, use <b>Email me a link</b> on the booking page.</p>${agreement ? `
        <p style="font-size:13px;color:#6b5d70">You agreed to the
          <a href="${esc(agreement.link)}" style="color:#5c2160">AYBKK student agreement (${esc(agreement.version)})</a>.
          If someone else bought this for you, please read it before class.</p>` : ''}`),
    }),
  },

  // A bill paid (2 Dec 2026): something staff asked this student to pay, paid at the desk
  // (via: cash, transfer, card) or online. No pass comes with it. link signs in once.
  billReceipt: {
    en: ({ name, item, amount, base, fee, vat, refno, via, link }) => {
      const how = { cash: 'Cash at the shala', transfer: 'Bank transfer at the shala', card: 'Card at the shala' }[via] || 'Online';
      return {
        subject: `AYBKK receipt: ${item}`,
        text: [
          `Hello ${name},`, '',
          `Thank you. We received your payment for ${item}.`,
          `Paid ${baht(amount)} (${baht(base)}${fee ? ` + ${baht(fee)} online transaction fee` : ''} + ${baht(vat)} VAT 7%).`,
          `Paid by: ${how}. Reference ${refno}.`, '',
          `Your account: ${link}`,
          'That link signs you in once.', '',
          'See you in the shala.',
        ].join('\n'),
        html: shell(`
          <p>Hello ${esc(name)},</p>
          <p>Thank you. We received your payment for <b>${esc(item)}</b>.</p>
          <table style="width:100%;font-size:14px;margin:16px 0">
            <tr><td style="color:#6b5d70">For</td><td align="right">${esc(item)}</td></tr>
            <tr><td style="color:#6b5d70">Price</td><td align="right">${baht(base)}</td></tr>
            ${fee ? `<tr><td style="color:#6b5d70">Online transaction fee</td><td align="right">${baht(fee)}</td></tr>` : ''}
            <tr><td style="color:#6b5d70">VAT 7%</td><td align="right">${baht(vat)}</td></tr>
            <tr><td style="padding-top:8px"><b>Paid</b></td>
                <td align="right" style="padding-top:8px"><b>${baht(amount)}</b></td></tr>
            <tr><td style="color:#6b5d70">Paid by</td><td align="right">${esc(how)}</td></tr>
            <tr><td style="color:#6b5d70">Reference</td><td align="right">${esc(refno)}</td></tr>
          </table>
          <p style="text-align:center;margin:22px 0">
            <a href="${esc(link)}" style="background:#5c2160;color:#fdf7fa;text-decoration:none;
               padding:12px 26px;border-radius:8px;display:inline-block;font-weight:600">My account</a></p>
          <p style="font-size:13px;color:#6b5d70">That button signs you in once, on any phone.</p>`),
      };
    },
  },

  // A copy of the student agreement, as signed. text: that version's agreement in this
  // language (bkk-api.js CONSENT_TEXT), so the words are the ones that were on screen, in their
  // groups. other: ticked at checkout by someone with this profile's email ('checkout-email').
  agreement: Object.fromEntries(Object.entries({
    en: { subject: v => `Your copy: AYBKK student agreement (${v})`, hello: n => `Hello ${n},`,
      intro: 'This is your copy of the AYBKK student agreement you agreed to.',
      other: 'Someone bought an AYBKK pass with this email and agreed to the student agreement at checkout. This is the copy. If someone else bought this for you, please read it before class.',
      more: 'The agreement and the Privacy notice online:' },
    th: { subject: v => `สำเนาข้อตกลงนักเรียน AYBKK (${v})`, hello: n => `สวัสดี ${n}`,
      intro: 'นี่คือสำเนาข้อตกลงนักเรียน AYBKK ที่คุณยอมรับไว้',
      other: 'มีผู้ซื้อแพ็กเกจ AYBKK ด้วยอีเมลนี้ และยอมรับข้อตกลงนักเรียนตอนชำระเงิน นี่คือสำเนา หากมีคนอื่นซื้อให้คุณ กรุณาอ่านก่อนเข้าคลาส',
      more: 'อ่านข้อตกลงและประกาศความเป็นส่วนตัวออนไลน์:' },
    zh: { subject: v => `你的副本：AYBKK 学生协议（${v}）`, hello: n => `${n}，你好：`,
      intro: '这是你同意的 AYBKK 学生协议副本。',
      other: '有人用这个邮箱购买了 AYBKK 课程卡，并在付款时同意了学生协议。这是副本。如果是别人替你购买的，请在上课前阅读。',
      more: '在线查看协议和隐私声明：' },
    ru: { subject: v => `Ваша копия: соглашение ученика AYBKK (${v})`, hello: n => `Здравствуйте, ${n}!`,
      intro: 'Это ваша копия соглашения ученика AYBKK, с которым вы согласились.',
      other: 'Кто-то купил абонемент AYBKK с этим email и при оплате согласился с соглашением ученика. Это копия. Если абонемент купили для вас, пожалуйста, прочитайте его до занятия.',
      more: 'Соглашение и уведомление о конфиденциальности онлайн:' },
  }).map(([lang, w]) => [lang, ({ name, signedName, other, version, text, under20, date, since, link }) => {
    const fill = (s, o) => String(s).replace(/\{(\w+)\}/g, (all, k) => (o[k] != null ? String(o[k]) : all));
    let n = 0;
    const groups = text.groups.map(([h, ls]) => [h, ls.map(l => [++n, fill(l, { since: since || '…' })])]);
    // "Signed as ... · v1" without the screen's "We email you a copy": this is that copy.
    const signed = fill(text.signed.slice(0, text.signed.indexOf('{version}') + '{version}'.length),
      { name: signedName || name, date, version });
    const tick = under20 ? text.tickUnder20 : text.tick;
    const intro = other ? w.other : w.intro;
    return {
      subject: w.subject(version),
      text: [w.hello(name), '', intro, '', `${text.title} · ${version}`,
        ...groups.flatMap(([h, ls]) => ['', h, ...ls.map(([i, l]) => `${i}. ${l}`)]), '',
        `[x] ${tick}`, signed, '', `${w.more} ${link}`].join('\n'),
      html: shell(`
        <p>${esc(w.hello(name))}</p><p>${esc(intro)}</p>
        <h3 style="margin:18px 0 8px">${esc(text.title)} · ${esc(version)}</h3>
        ${groups.map(([h, ls]) => `<p style="margin:14px 0 4px;font-weight:700">${esc(h)}</p>
        <ol start="${ls[0][0]}" style="padding-left:20px;margin:0">${ls.map(([, l]) => `<li style="margin:0 0 8px">${esc(l)}</li>`).join('')}</ol>`).join('')}
        <p style="margin:14px 0 4px">&#9745; ${esc(tick)}</p>
        <p style="font-size:13px;color:#6b5d70;margin:0">${esc(signed)}</p>
        <p style="font-size:13px;margin-top:18px">${esc(w.more)} <a href="${esc(link)}" style="color:#5c2160">${esc(link)}</a></p>`),
    };
  }])),

  // The tee pre-order receipt (24 Nov 2026), in the buyer's language (zh, or en for every other).
  // items: [{ designName, colourName, size, qty, unitThb }]. oversold: paid, but those tees ran
  // out, so staff swap a size or refund. No sign-in link and no pass: a tee buyer has neither.
  teeReceipt: Object.fromEntries(Object.entries({
    en: { subject: (t, o) => o ? `AYBKK tee order: payment received, ${t}` : `Your AYBKK tee order: ${t}`, hello: n => `Hello ${n},`,
      paid: 'Thank you. Your payment is received and your tees are reserved.',
      oversold: 'Thank you. Your payment is received, but some of these tees sold out while you were paying. We will message you within 3 days to swap a size or refund you in full.',
      price: 'Price', fee: 'Online transaction fee', vat: 'VAT 7%', total: 'Paid', ref: 'Reference',
      pickupH: 'Collect from', pickup: 'An AYBKK team member hands you your tees at this pickup point. They will contact you on WeChat.',
      link: 'Your order, any time:', linkBtn: 'See my order',
      english: 'The payment page was in English. This email is your receipt.' },
    zh: { subject: (t, o) => o ? `AYBKK T恤订单：已收到付款，${t}` : `你的 AYBKK T恤订单：${t}`, hello: n => `${n}，你好：`,
      paid: '谢谢！我们已收到你的付款，你的T恤已为你保留。',
      oversold: '谢谢！我们已收到你的付款，但在你付款期间，其中部分T恤已售完。我们会在 3 天内联系你，为你换一个尺码或全额退款。',
      price: '价格', fee: '在线交易手续费', vat: '增值税 7%', total: '已付', ref: '订单号',
      pickupH: '领取点', pickup: 'AYBKK 成员会在这个领取点把T恤交给你，并会通过微信联系你。',
      link: '随时查看你的订单：', linkBtn: '查看我的订单',
      english: '付款页面是英文的。这封邮件就是你的收据。' },
  }).map(([lang, w]) => [lang, ({ name, title, items, base, fee, vat, amount, refno, pickup, link, oversold }) => {
    const line = it => `${it.designName} · ${it.colourName} · ${it.size} × ${it.qty}`;
    return {
      subject: w.subject(title, oversold),
      text: [w.hello(name), '', oversold ? w.oversold : w.paid, '',
        ...items.map(it => `${line(it)}  ${baht(it.unitThb)} × ${it.qty} = ${baht(it.unitThb * it.qty)}`), '',
        `${w.price}: ${baht(base)}`, `${w.fee}: ${baht(fee)}`, `${w.vat}: ${baht(vat)}`, `${w.total}: ${baht(amount)}`,
        `${w.ref}: ${refno}`, '', `${w.pickupH}: ${pickup}`, w.pickup, '', `${w.link} ${link}`, '', w.english].join('\n'),
      html: shell(`
        <p>${esc(w.hello(name))}</p>
        <p${oversold ? ' style="background:#fbe7f0;padding:12px 14px;border-radius:8px"' : ''}>${esc(oversold ? w.oversold : w.paid)}</p>
        <table style="width:100%;font-size:14px;margin:16px 0">
          ${items.map(it => `<tr><td>${esc(line(it))}</td><td align="right">${baht(it.unitThb * it.qty)}</td></tr>`).join('')}
          <tr><td style="color:#6b5d70;padding-top:8px">${esc(w.price)}</td><td align="right" style="padding-top:8px">${baht(base)}</td></tr>
          <tr><td style="color:#6b5d70">${esc(w.fee)}</td><td align="right">${baht(fee)}</td></tr>
          <tr><td style="color:#6b5d70">${esc(w.vat)}</td><td align="right">${baht(vat)}</td></tr>
          <tr><td style="padding-top:8px"><b>${esc(w.total)}</b></td><td align="right" style="padding-top:8px"><b>${baht(amount)}</b></td></tr>
          <tr><td style="color:#6b5d70">${esc(w.ref)}</td><td align="right">${esc(refno)}</td></tr>
        </table>
        <p><b>${esc(w.pickupH)}:</b> ${esc(pickup)}<br><span style="font-size:13px;color:#6b5d70">${esc(w.pickup)}</span></p>
        <p style="text-align:center;margin:22px 0">
          <a href="${esc(link)}" style="background:#5c2160;color:#fdf7fa;text-decoration:none;
             padding:12px 26px;border-radius:8px;display:inline-block;font-weight:600">${esc(w.linkBtn)}</a></p>
        <p style="font-size:13px;color:#6b5d70">${esc(w.link)} ${esc(link)}</p>
        <p style="font-size:13px;color:#6b5d70">${esc(w.english)}</p>`),
    };
  }])),

  classCancelled: {
    en: ({ name, className, date, time, reason }) => ({
      subject: `Class cancelled — ${className}, ${date}`,
      text: [
        `Hello ${name},`, '',
        `We have had to cancel ${className} on ${date} at ${time}.`,
        reason ? `Reason: ${reason}` : '',
        '',
        'Your credit has been returned — you have lost nothing.',
        'You can book another class whenever suits you.', '',
        'Sorry for the change.',
      ].filter(Boolean).join('\n'),
      html: shell(`
        <p>Hello ${esc(name)},</p>
        <p>We have had to cancel <b>${esc(className)}</b> on ${esc(date)} at ${esc(time)}.</p>
        ${reason ? `<p style="color:#6b5d70">${esc(reason)}</p>` : ''}
        <p style="background:#fbe7f0;padding:12px 14px;border-radius:8px">
          <b>Your credit has been returned.</b> You have lost nothing — book another
          class whenever suits you.</p>
        <p style="font-size:13px;color:#6b5d70">Sorry for the change.</p>`),
    }),
  },

  signin: {
    en: ({ name, link }) => ({
      subject: 'Your AYBKK sign-in link',
      text: [
        `Hello ${name},`, '',
        'Open this link to get back to your pass and bookings:',
        link, '',
        'It works once and expires in 30 minutes.',
        'If you did not ask for this, you can ignore it — nothing has changed.',
      ].join('\n'),
      html: shell(`
        <p>Hello ${esc(name)},</p>
        <p>Here is your way back to your pass and bookings.</p>
        <p style="text-align:center;margin:22px 0">
          <a href="${esc(link)}" style="background:#5c2160;color:#fdf7fa;text-decoration:none;
             padding:12px 26px;border-radius:8px;display:inline-block;font-weight:600">Open my pass</a></p>
        <p style="font-size:13px;color:#6b5d70">It works once and expires in 30 minutes.
        If you did not ask for this, ignore it — nothing has changed.</p>`),
    }),
  },

  // The Monday letter: double opt-in. Nothing is sent until this is tapped.
  letterConfirm: {
    en: ({ link }) => ({
      subject: 'Confirm your AYBKK Monday letter',
      text: ['Tap the button to get the AYBKK letter every Monday: a short read from the shala, with one small thing to try on your mat that week.', '', link, '', 'If you did not sign up, ignore this email. We will send you nothing.'].join('\n'),
      html: shell(`
        <p>Tap the button to get the AYBKK letter every Monday: a short read from the shala, with one small thing to try on your mat that week.</p>
        <p style="text-align:center;margin:22px 0">
          <a href="${esc(link)}" style="background:#5c2160;color:#fdf7fa;text-decoration:none;
             padding:12px 26px;border-radius:8px;display:inline-block;font-weight:600">Yes, send me the letter</a></p>
        <p style="font-size:13px;color:#6b5d70">If you did not sign up, ignore this email. We will send you nothing.</p>`),
    }),
    th: ({ link }) => ({
      subject: 'ยืนยันการรับจดหมาย AYBKK ทุกวันจันทร์',
      text: ['กดปุ่มด้านล่างเพื่อรับจดหมายจาก AYBKK ทุกวันจันทร์ อ่านสั้น ๆ พร้อมสิ่งเล็ก ๆ หนึ่งอย่างให้ลองบนเสื่อในสัปดาห์นั้น', '', link, '', 'หากคุณไม่ได้สมัคร ไม่ต้องทำอะไร เราจะไม่ส่งอะไรถึงคุณ'].join('\n'),
      html: shell(`
        <p>กดปุ่มด้านล่างเพื่อรับจดหมายจาก AYBKK ทุกวันจันทร์ อ่านสั้น ๆ พร้อมสิ่งเล็ก ๆ หนึ่งอย่างให้ลองบนเสื่อในสัปดาห์นั้น</p>
        <p style="text-align:center;margin:22px 0">
          <a href="${esc(link)}" style="background:#5c2160;color:#fdf7fa;text-decoration:none;
             padding:12px 26px;border-radius:8px;display:inline-block;font-weight:600">ยืนยัน ส่งจดหมายให้ฉัน</a></p>
        <p style="font-size:13px;color:#6b5d70">หากคุณไม่ได้สมัคร ไม่ต้องทำอะไร เราจะไม่ส่งอะไรถึงคุณ</p>`),
    }),
    zh: ({ link }) => ({
      subject: '请确认订阅 AYBKK 每周一来信',
      text: ['点击下方按钮，每周一收到 AYBKK 的来信：几分钟就能读完，附上一件本周可以在垫子上尝试的小事。', '', link, '', '如果不是您本人订阅，请忽略此邮件，我们不会发送任何内容。'].join('\n'),
      html: shell(`
        <p>点击下方按钮，每周一收到 AYBKK 的来信：几分钟就能读完，附上一件本周可以在垫子上尝试的小事。</p>
        <p style="text-align:center;margin:22px 0">
          <a href="${esc(link)}" style="background:#5c2160;color:#fdf7fa;text-decoration:none;
             padding:12px 26px;border-radius:8px;display:inline-block;font-weight:600">确认订阅</a></p>
        <p style="font-size:13px;color:#6b5d70">如果不是您本人订阅，请忽略此邮件，我们不会发送任何内容。</p>`),
    }),
    ru: ({ link }) => ({
      subject: 'Подтвердите подписку на письмо AYBKK по понедельникам',
      text: ['Нажмите кнопку, чтобы получать письмо AYBKK каждый понедельник: короткое чтение из шалы и одно небольшое задание на коврик на эту неделю.', '', link, '', 'Если вы не подписывались, просто проигнорируйте это письмо. Мы ничего не пришлём.'].join('\n'),
      html: shell(`
        <p>Нажмите кнопку, чтобы получать письмо AYBKK каждый понедельник: короткое чтение из шалы и одно небольшое задание на коврик на эту неделю.</p>
        <p style="text-align:center;margin:22px 0">
          <a href="${esc(link)}" style="background:#5c2160;color:#fdf7fa;text-decoration:none;
             padding:12px 26px;border-radius:8px;display:inline-block;font-weight:600">Да, присылайте письмо</a></p>
        <p style="font-size:13px;color:#6b5d70">Если вы не подписывались, просто проигнорируйте это письмо. Мы ничего не пришлём.</p>`),
    }),
  },
};

// Falls back to English for any language not written yet, rather than sending
// nothing. A student getting English is a small failure; silence is a big one.
function render(kind, lang, data) {
  const set = TEMPLATES[kind];
  if (!set) throw new Error(`unknown mail template: ${kind}`);
  return (set[lang] || set.en)(data);
}

module.exports = { sendMail, mailStatus, render, outbox };
