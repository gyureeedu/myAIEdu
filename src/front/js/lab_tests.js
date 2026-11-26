// 실습 테스트: 버튼을 누르면 실제 API를 호출하고 통과/실패를 바로 보여 준다.
// 쓰기 테스트는 검증에서 막히는 잘못된 입력만 보내므로 저장되는 데이터가 없다.
import { labCohorts, labCreateStudent, labCurriculum, labLesson, labStudent } from "./api.js";
import { $, esc } from "./util.js";

const pass = (detail) => ({ pass: true, detail });
const fail = (detail) => ({ pass: false, detail });

// 각 테스트는 실행 결과 { pass, detail }을 돌려준다. detail은 사람이 읽는 한 문장이다.
const CASES = [
  {
    id: "curriculum-8",
    title: "커리큘럼은 8주 과정이다",
    run: async () => {
      const r = await labCurriculum();
      const n = r.data?.lessons?.length;
      if (r.status === 200 && n === 8) return pass(`응답 ${r.status}, 회차 ${n}개 확인`);
      return fail(`응답 ${r.status}, 회차 ${n ?? "없음"}`);
    },
  },
  {
    id: "lesson-1",
    title: "1주차 상세에는 실습 내용과 안전 교육이 있다",
    run: async () => {
      const r = await labLesson(1);
      const l = r.data;
      if (r.status === 200 && l?.week_no === 1 && l.practice && l.safety_topic) return pass("1주차 실습과 안전 교육 확인");
      return fail(`응답 ${r.status}`);
    },
  },
  {
    id: "lesson-missing",
    title: "없는 주차(99)를 요청하면 404와 안내 문장이 온다",
    run: async () => {
      const r = await labLesson(99);
      if (r.status === 404 && r.data?.error) return pass(`404, "${r.data.error}"`);
      return fail(`응답 ${r.status}`);
    },
  },
  {
    id: "cohorts-seats",
    title: "기수마다 남은 좌석 = 정원 - 신청 수 이다",
    run: async () => {
      const r = await labCohorts();
      const list = r.data;
      if (r.status !== 200 || !Array.isArray(list) || list.length === 0) return fail(`응답 ${r.status}, 기수 없음`);
      const bad = list.find((c) => c.remaining !== Math.max(c.capacity - c.enrolled, 0));
      if (bad) return fail(`${bad.name}: 남은 좌석 값이 맞지 않음`);
      return pass(`기수 ${list.length}개 모두 확인`);
    },
  },
  {
    id: "student-missing",
    title: "없는 수강생 번호(999999)는 404가 온다",
    run: async () => {
      const r = await labStudent(999999);
      if (r.status === 404 && r.data?.error) return pass(`404, "${r.data.error}"`);
      return fail(`응답 ${r.status}`);
    },
  },
  {
    id: "validate-phone",
    title: "잘못된 연락처는 422로 막힌다 (저장 안 됨)",
    run: async () => {
      const r = await labCreateStudent({ name: "실습", phone: "12-34" });
      if (r.status === 422 && String(r.data?.error).includes("연락처")) return pass(`422, "${r.data.error}"`);
      return fail(`응답 ${r.status}`);
    },
  },
  {
    id: "validate-name",
    title: "공백만 있는 이름은 422로 막힌다 (저장 안 됨)",
    run: async () => {
      const r = await labCreateStudent({ name: "   ", phone: "010-1234-5678" });
      if (r.status === 422 && String(r.data?.error).includes("이름")) return pass(`422, "${r.data.error}"`);
      return fail(`응답 ${r.status}`);
    },
  },
  {
    id: "validate-age",
    title: "허용되지 않은 연령대(30s)는 422로 막힌다 (저장 안 됨)",
    run: async () => {
      const r = await labCreateStudent({ name: "실습", phone: "010-1234-5678", age_group: "30s" });
      if (r.status === 422 && String(r.data?.error).includes("연령대")) return pass(`422, "${r.data.error}"`);
      return fail(`응답 ${r.status}`);
    },
  },
];

function setState(li, state, text) {
  li.dataset.state = state; // waiting | running | pass | fail
  li.querySelector(".test-result").textContent = text;
}

// 한 테스트를 실행하고 결과를 그 줄에 바로 표시한다. 네트워크 오류도 실패로 보여 준다.
async function runCase(li) {
  const c = CASES.find((x) => x.id === li.dataset.id);
  const btn = li.querySelector("[data-case]");
  btn.disabled = true;
  setState(li, "running", "실행 중...");
  try {
    const r = await c.run();
    setState(li, r.pass ? "pass" : "fail", `${r.pass ? "✔ 통과" : "✘ 실패"} · ${r.detail}`);
  } catch (e) {
    setState(li, "fail", `✘ 실패 · 서버에 연결하지 못했습니다 (${e.message})`);
  } finally {
    btn.disabled = false;
  }
}

export function initLabTests() {
  $("testList").innerHTML = CASES.map((c) => `
    <li data-id="${esc(c.id)}" data-state="waiting">
      <span class="test-title">${esc(c.title)}</span>
      <button class="btn btn-sm" type="button" data-case>실행</button>
      <span class="test-result">대기 중</span>
    </li>`).join("");

  $("testList").onclick = (e) => {
    const btn = e.target.closest("[data-case]");
    if (btn) runCase(btn.closest("li"));
  };

  // 모두 실행: 한 개씩 순서대로 돌린다 (서버에 동시에 요청을 몰지 않는다)
  $("runAllTests").onclick = async () => {
    const all = $("runAllTests");
    all.disabled = true;
    for (const li of $("testList").querySelectorAll("li")) await runCase(li);
    all.disabled = false;
  };
}
