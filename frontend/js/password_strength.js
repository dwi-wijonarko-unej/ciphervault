const PasswordStrength = (() => {
  const COMMON = [
    "password", "password1", "password123", "123456", "1234567", "12345678",
    "123456789", "1234567890", "qwerty", "qwerty123", "letmein", "admin",
    "admin123", "welcome", "welcome1", "iloveyou", "monkey", "dragon",
    "football", "baseball", "sunshine", "princess", "abc123", "abcd1234",
    "000000", "111111", "passw0rd", "passw0rd1", "secret", "login",
    "master", "shadow", "superman", "trustno1", "hunter", "freedom",
    "starwars", "helloworld", "test123", "test1234", "changeme",
    "ciphervault", "crypto", "blockchain", "ethereum", "bitcoin",
  ];

  const LEVEL_KEYS = [
    "auth.strength_0",
    "auth.strength_1",
    "auth.strength_2",
    "auth.strength_3",
    "auth.strength_4",
  ];

  const MIN_LENGTH = 6;
  const GUESSES_PER_SECOND = 1e10;

  const RULES = [
    { id: "length", test: (pw) => pw.length >= 8 },
    { id: "case", test: (pw) => /[a-z]/.test(pw) && /[A-Z]/.test(pw) },
    { id: "number", test: (pw) => /[0-9]/.test(pw) },
    { id: "symbol", test: (pw) => /[^A-Za-z0-9]/.test(pw) },
  ];

  let lastState = null;

  function charsetSize(pw) {
    let size = 0;
    if (/[a-z]/.test(pw)) size += 26;
    if (/[A-Z]/.test(pw)) size += 26;
    if (/[0-9]/.test(pw)) size += 10;
    if (/[^A-Za-z0-9]/.test(pw)) size += 33;
    if (/[^\x00-\x7F]/.test(pw)) size += 100;
    return size || 1;
  }

  function hasSequence(pw) {
    const s = pw.toLowerCase();
    for (let i = 0; i + 2 < s.length; i++) {
      const a = s.charCodeAt(i);
      const b = s.charCodeAt(i + 1);
      const c = s.charCodeAt(i + 2);
      if (b - a === 1 && c - b === 1) return true;
      if (a - b === 1 && b - c === 1) return true;
    }
    return false;
  }

  function penalties(pw, username) {
    const lower = pw.toLowerCase();
    let p = 0;

    if (COMMON.includes(lower)) p += 60;
    else if (COMMON.some((c) => lower.includes(c) && c.length >= 5)) p += 30;

    if (/^(.)\1+$/.test(pw)) p += 50;
    if (/(.)\1\1/.test(lower)) p += 10;
    if (hasSequence(pw)) p += 20;
    if (/^[0-9]+$/.test(pw)) p += 20;
    if (/^[a-z]+$/.test(pw) || /^[A-Z]+$/.test(pw)) p += 15;

    const u = (username || "").trim().toLowerCase();
    if (u.length >= 3 && lower.includes(u)) p += 25;

    return p;
  }

  function evaluate(password, username) {
    const pw = password || "";
    if (!pw) return { score: 0, bits: 0, seconds: 0, len: 0 };

    const raw = pw.length * Math.log2(charsetSize(pw));
    const bits = Math.max(0, raw - penalties(pw, username));

    let score;
    if (pw.length < MIN_LENGTH || bits < 28) score = 0;
    else if (bits < 40) score = 1;
    else if (bits < 56) score = 2;
    else if (bits < 72) score = 3;
    else score = 4;

    const seconds = Math.pow(2, bits) / 2 / GUESSES_PER_SECOND;

    return { score, bits: Math.round(bits), seconds, len: pw.length };
  }

  function formatNumber(n, compact) {
    try {
      return new Intl.NumberFormat(I18n.getLang() || "en", {
        notation: compact ? "compact" : "standard",
        maximumFractionDigits: n < 10 ? 1 : 0,
      }).format(n);
    } catch {
      return String(Math.round(n));
    }
  }

  function formatCrackTime(seconds) {
    if (!isFinite(seconds) || seconds < 1) return I18n.t("auth.time_instant");
    if (seconds < 60) return I18n.t("auth.time_seconds", { n: formatNumber(seconds, false) });
    if (seconds < 3600) return I18n.t("auth.time_minutes", { n: formatNumber(seconds / 60, false) });
    if (seconds < 86400) return I18n.t("auth.time_hours", { n: formatNumber(seconds / 3600, false) });
    if (seconds < 2592000) return I18n.t("auth.time_days", { n: formatNumber(seconds / 86400, false) });
    if (seconds < 31536000) return I18n.t("auth.time_months", { n: formatNumber(seconds / 2592000, false) });

    const years = seconds / 31536000;
    return I18n.t("auth.time_years", {
      n: formatNumber(years, years >= 1e6),
    });
  }

  function renderRules(rulesEl, pw) {
    if (!rulesEl) return;
    RULES.forEach((rule) => {
      const li = rulesEl.querySelector(`[data-rule="${rule.id}"]`);
      if (!li) return;
      const met = rule.test(pw);
      li.classList.toggle("met", met);
      const mark = li.querySelector(".pwd-rule-mark");
      if (mark) mark.textContent = met ? "✓" : "•";
    });
  }

  function render(meterEl, result, pw) {
    if (!meterEl) return result;

    if (!pw) {
      meterEl.classList.add("hidden");
      meterEl.removeAttribute("data-score");
      return result;
    }

    meterEl.classList.remove("hidden");
    meterEl.dataset.score = String(result.score);

    const labelEl = meterEl.querySelector(".pwd-strength-label");
    const bitsEl = meterEl.querySelector(".pwd-strength-bits");
    const crackEl = meterEl.querySelector(".pwd-strength-crack");
    const rulesEl = meterEl.querySelector(".pwd-rules");

    if (labelEl) labelEl.textContent = I18n.t(LEVEL_KEYS[result.score]);
    if (bitsEl) bitsEl.textContent = I18n.t("auth.strength_bits", { bits: result.bits });
    if (crackEl) crackEl.textContent = I18n.t("auth.crack_time", { time: formatCrackTime(result.seconds) });
    renderRules(rulesEl, pw);

    return result;
  }

  function update(password, username, meterEl) {
    const result = evaluate(password, username);
    lastState = { password, username, meterEl };
    render(meterEl, result, password);
    return result;
  }

  function refresh() {
    if (!lastState) return;
    render(
      lastState.meterEl,
      evaluate(lastState.password, lastState.username),
      lastState.password,
    );
  }

  return {
    MIN_LENGTH,
    LEVEL_KEYS,
    evaluate,
    update,
    refresh,
    formatCrackTime,
  };
})();

window.addEventListener("cv:i18n-changed", () => PasswordStrength.refresh());
