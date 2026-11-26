// 8주차 소개 페이지 예시: 문구를 화면에서 바로 고치고 브라우저에 저장한다.
// 서버 없이 파일만 열어 쓰는 실습이라 저장소로 localStorage를 쓴다 (같은 브라우저에서만 유지됨).

(function () {
  "use strict";

  const STORAGE_KEY = "myAIEdu.week08.landing";
  const editableEls = Array.from(document.querySelectorAll("[data-key]"));
  const toggleButton = document.getElementById("edit-toggle");
  const statusText = document.getElementById("edit-status");

  // '처음 문구로' 버튼을 위해 HTML에 적힌 원래 문구를 기억해 둔다.
  const defaults = Object.fromEntries(editableEls.map((el) => [el.dataset.key, el.textContent]));

  // 저장된 문구를 불러온다. 값이 깨져 있으면 원래 문구를 쓰도록 빈 객체를 돌려주되, 콘솔에 남긴다.
  function loadSaved() {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
    } catch (err) {
      console.warn("저장된 문구를 읽지 못해 처음 문구를 사용합니다.", err);
      return {};
    }
  }

  // 사용자가 쓴 글이므로 textContent로만 넣는다 (스크립트 삽입 방지).
  function applyTexts(texts) {
    editableEls.forEach((el) => {
      if (typeof texts[el.dataset.key] === "string") el.textContent = texts[el.dataset.key];
    });
  }

  function saveTexts() {
    const texts = Object.fromEntries(editableEls.map((el) => [el.dataset.key, el.textContent.trim()]));
    localStorage.setItem(STORAGE_KEY, JSON.stringify(texts));
  }

  // 편집 모드 전환. 마칠 때 저장해야 새로고침해도 문구가 남는다.
  function setEditing(on) {
    document.body.classList.toggle("editing", on);
    // 서식 붙여넣기로 HTML이 섞이지 않도록 일반 텍스트만 편집하게 한다.
    editableEls.forEach((el) => el.setAttribute("contenteditable", on ? "plaintext-only" : "false"));
    toggleButton.textContent = on ? "편집 마침" : "문구 편집";
    statusText.textContent = on ? "편집 중: 점선 안의 글을 눌러 고치세요" : "보기 모드";
    if (!on) saveTexts();
  }

  toggleButton.addEventListener("click", () => {
    setEditing(!document.body.classList.contains("editing"));
  });

  document.getElementById("reset-button").addEventListener("click", () => {
    if (!window.confirm("고친 문구를 모두 지우고 처음 문구로 돌아갈까요?")) return;
    localStorage.removeItem(STORAGE_KEY);
    applyTexts(defaults);
  });

  applyTexts(loadSaved());
})();
