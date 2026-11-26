// API 실습 대시보드: 서버가 내보내는 OpenAPI 명세를 읽어 엔드포인트 카드를 그린다.
// 명세는 라우터 코드에서 자동으로 만들어지므로, 라우터를 고치면 이 화면도 함께 바뀐다.
import { getOpenApi, runGet } from "./api.js";
import { $, esc } from "./util.js";

const METHODS = ["get", "post", "put", "patch", "delete"];

// 명세의 경로를 첫 번째 태그별로 묶는다. 태그가 없으면 "기타"로 묶는다.
function groupByTag(spec) {
  const groups = new Map();
  for (const [path, item] of Object.entries(spec.paths || {})) {
    for (const method of METHODS) {
      const op = item[method];
      if (!op) continue;
      const tag = (op.tags && op.tags[0]) || "기타";
      if (!groups.has(tag)) groups.set(tag, []);
      const pathParams = (op.parameters || []).filter((p) => p.in === "path");
      groups.get(tag).push({ method, path, op, pathParams });
    }
  }
  return groups;
}

// 엔드포인트 카드 하나의 HTML. 서버에서 온 문자열은 모두 esc()를 거친다.
// 읽기(GET)만 실행 버튼을 준다. 쓰기 요청은 실습 화면에서 실행하지 않는다.
function cardHtml(ep) {
  const { method, path, op, pathParams } = ep;
  const title = esc(op.summary || op.operationId || "");
  const desc = op.description ? `<p class="ep-desc">${esc(op.description)}</p>` : "";
  const inputs = pathParams.map((p) => `
    <label class="ep-param">${esc(p.name)}
      <input type="text" data-param="${esc(p.name)}" placeholder="예: 1">
    </label>`).join("");
  const action = method === "get"
    ? `<button class="btn btn-sm" type="button" data-run>실행</button>`
    : `<span class="ep-note">이 화면에서는 읽기(GET) 요청만 실행합니다.</span>`;
  return `
    <article class="ep" data-path="${esc(path)}">
      <div class="ep-head">
        <span class="verb verb-${esc(method)}">${esc(method.toUpperCase())}</span>
        <code class="ep-path">${esc(path)}</code>
      </div>
      <p class="ep-title">${title}</p>
      ${desc}
      <div class="ep-form">${inputs}${action}</div>
      <pre class="ep-result" hidden></pre>
    </article>`;
}

// 실행 버튼 클릭을 한 곳에서 받는다 (카드마다 리스너를 달지 않는다).
async function onRun(e) {
  const btn = e.target.closest("[data-run]");
  if (!btn) return;
  const card = btn.closest(".ep");
  const out = card.querySelector(".ep-result");

  const pathParams = {};
  card.querySelectorAll("[data-param]").forEach((i) => {
    pathParams[i.dataset.param] = i.value.trim();
  });
  // 경로 변수가 비어 있으면 서버를 부르지 않고 안내만 한다
  if (Object.values(pathParams).some((v) => v === "")) {
    out.textContent = "경로 값을 모두 입력해 주세요.";
    out.classList.add("err");
    out.hidden = false;
    return;
  }

  // 누르자마자 반응을 보여 준다: 버튼 문구와 결과 칸에 호출 중 표시
  btn.disabled = true;
  btn.textContent = "호출 중...";
  out.hidden = false;
  out.classList.remove("err");
  out.textContent = "요청을 보내는 중입니다...";
  try {
    const res = await runGet(card.dataset.path, pathParams);
    // 상태 줄 + 본문. textContent라 서버 값을 그대로 넣어도 안전하다
    out.textContent = `HTTP ${res.status} ${res.ok ? "성공" : "오류"} · ${res.ms}ms\n`
      + JSON.stringify(res.data, null, 2);
    out.classList.toggle("err", !res.ok);
  } catch (err) {
    out.textContent = `서버에 연결하지 못했습니다 (${err.message})`;
    out.classList.add("err");
  } finally {
    btn.disabled = false;
    btn.textContent = "실행";
  }
}

export async function loadApiLab() {
  try {
    const spec = await getOpenApi();
    const groups = groupByTag(spec);
    $("apiLab").innerHTML = [...groups].map(([tag, eps]) => `
      <div class="api-group">
        <h3>${esc(tag)}</h3>
        ${eps.map(cardHtml).join("")}
      </div>`).join("");
    $("apiLab").onclick = onRun; // onclick 대입은 여러 번 불러도 리스너가 쌓이지 않는다
  } catch (e) {
    $("apiLab").innerHTML = `<p class="sub">${esc(e.message)}</p>`;
  }
}
