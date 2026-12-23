(() => {
  "use strict";
  const el = id => document.getElementById(id);
  const board = el("board"), draw = el("draw"), languageChoice = el("language-choice");
  const sizes = { 2: 10, 4: 7, 5: 5, 7: 3 };
  const translations = {
    ru: { bombs: "Количество бомб", draw: "Выдать сигнал", board: "Поле Mines, 5 на 5", star: "Звезда", closed: "Закрыто", cleared: "Поле очищено.", count: "Открыто клеток — ", note: "Нажмите «Выдать сигнал» для обновления поля." },
    en: { bombs: "Number of bombs", draw: "Get signal", board: "Mines board, 5 by 5", star: "Star", closed: "Closed", cleared: "Board cleared.", count: "Cells revealed: ", note: "Press “Get signal” to update the board." },
  };
  let saved;
  try { saved = localStorage.getItem("mines-language"); } catch {}
  const hint = window.Telegram?.WebApp?.initDataUnsafe?.user?.language_code;
  let language = translations[saved] ? saved : hint && !/^ru/i.test(hint) ? "en" : "ru";
  let bombs = Number(document.querySelector('input[name="bombs"]:checked').value), telegram;
  const t = key => translations[language][key];
  function translate() {
    document.documentElement.lang = language;
    languageChoice.value = language;
    document.querySelector(".bombs legend").textContent = t("bombs");
    draw.textContent = t("draw");
    el("demo-note").textContent = t("note");
    board.setAttribute("aria-label", t("board"));
    board.querySelectorAll(".tile").forEach(tile => tile.setAttribute("aria-label", t(tile.classList.contains("open") ? "star" : "closed")));
    el("announcement").textContent = "";
  }
  function render(picks = []) {
    const order = new Map(picks.map((index, i) => [index, i]));
    const rows = document.createDocumentFragment();
    for (let y = 0; y < 5; y++) {
      const row = document.createElement("div");
      row.className = "board-row";
      row.setAttribute("role", "row");
      for (let x = 0; x < 5; x++) {
        const index = 5 * y + x, open = order.has(index);
        const tile = document.createElement("span");
        tile.className = open ? "tile open" : "tile";
        tile.setAttribute("role", "cell");
        tile.setAttribute("aria-label", t(open ? "star" : "closed"));
        if (open) tile.style.setProperty("--delay", order.get(index) * 23 + "ms");
        row.append(tile);
      }
      rows.append(row);
    }
    board.replaceChildren(rows);
  }
  function randomBelow(n) {
    const word = new Uint32Array(1), limit = 2 ** 32 - (2 ** 32 % n);
    do { crypto.getRandomValues(word); } while (word[0] >= limit);
    return word[0] % n;
  }
  function randomCells(count) {
    const cells = Array.from({length: 25}, (_, i) => i);
    for (let i = 0; i < count; i++) {
      const j = i + randomBelow(cells.length - i);
      [cells[i], cells[j]] = [cells[j], cells[i]];
    }
    return cells.slice(0, count);
  }
  function connectTelegram() {
    const app = window.Telegram?.WebApp;
    if (telegram || !app || app.platform === "unknown") return;
    telegram = app;
    document.documentElement.classList.add("in-telegram");
    app.ready(); app.expand();
    if (!saved && app.initDataUnsafe?.user?.language_code) {
      language = /^ru/i.test(app.initDataUnsafe.user.language_code) ? "ru" : "en";
      translate();
    }
    if (app.isVersionAtLeast("6.9")) {
      app.setHeaderColor("#0a101e"); app.setBackgroundColor("#0a101e");
    }
  }
  languageChoice.addEventListener("change", () => {
    if (!translations[languageChoice.value]) return;
    language = saved = languageChoice.value;
    try { localStorage.setItem("mines-language", language); } catch {}
    translate();
  });
  document.querySelectorAll('input[name="bombs"]').forEach(choice => {
    choice.addEventListener("change", () => {
      if (!choice.checked) return;
      bombs = Number(choice.value); render();
      el("announcement").textContent = t("cleared");
      if (telegram?.isVersionAtLeast("6.1")) telegram.HapticFeedback.selectionChanged();
    });
  });
  draw.addEventListener("click", () => {
    const cells = randomCells(sizes[bombs]);
    render(cells);
    el("announcement").textContent = t("count") + cells.length + ".";
    if (telegram?.isVersionAtLeast("6.1")) telegram.HapticFeedback.impactOccurred("light");
  });
  translate(); render();
  el("telegram-sdk").addEventListener("load", connectTelegram, {once: true});
  connectTelegram();
})();
