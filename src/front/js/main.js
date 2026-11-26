// 진입점: 화면 모듈을 초기화한다. 새 화면은 모듈을 만들고 여기서 호출한다.
import { initApplyForm, loadCohorts } from "./apply.js";
import { loadApiLab } from "./api_lab.js";
import { initLabTests } from "./lab_tests.js";
import { loadCurriculum } from "./curriculum.js";

initApplyForm();
loadCurriculum();
loadCohorts();
loadApiLab();
initLabTests();
