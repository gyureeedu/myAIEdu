// 7주차 프로필 카드 예시: 입력란의 문구를 카드에 그대로 옮겨 보여 준다.
// 사용자가 붙여 넣은 글을 다루므로 innerHTML 대신 textContent만 쓴다 (스크립트 삽입 방지).

(function () {
  "use strict";

  const form = document.getElementById("profile-form");
  const strengthList = document.getElementById("card-strengths");
  const warning = document.getElementById("privacy-warning");

  // 7주차 안전 교육(고객 정보 보호)을 화면에서도 상기시키기 위한 간단한 탐지.
  // 업무용 연락처를 막으려는 것이 아니라, 개인 휴대폰·주민번호가 공개 카드에 실리는 실수를 줄이려는 목적이다.
  const sensitivePatterns = [
    { label: "개인 휴대폰 번호", pattern: /01[016789][-\s]?\d{3,4}[-\s]?\d{4}/ },
    { label: "주민등록번호", pattern: /\d{6}[-\s]?[1-4]\d{6}/ },
  ];

  // 입력값 전체를 읽어 카드와 경고 문구를 다시 그린다.
  function render() {
    const data = new FormData(form);

    document.querySelectorAll(".card [data-field]").forEach((el) => {
      el.textContent = String(data.get(el.dataset.field) || "").trim();
    });

    renderStrengths(String(data.get("strengths") || ""));
    renderWarning(Array.from(data.values()).join(" "));
  }

  // 강점은 줄 단위로 나눠 목록으로 보여 준다. 빈 줄은 건너뛴다.
  function renderStrengths(text) {
    strengthList.replaceChildren(
      ...text
        .split("\n")
        .map((line) => line.trim())
        .filter(Boolean)
        .slice(0, 3)
        .map((line) => {
          const li = document.createElement("li");
          li.textContent = line;
          return li;
        })
    );
  }

  // 공개되는 카드이므로 개인정보로 보이는 값이 있으면 경고를 띄운다.
  function renderWarning(allText) {
    const found = sensitivePatterns.filter((p) => p.pattern.test(allText)).map((p) => p.label);
    warning.hidden = found.length === 0;
    warning.textContent = found.length
      ? `⚠️ ${found.join(", ")}로 보이는 값이 있습니다. 공개 카드에는 업무용 연락처를 권합니다.`
      : "";
  }

  form.addEventListener("input", render);
  document.getElementById("print-button").addEventListener("click", () => window.print());
  render();
})();
