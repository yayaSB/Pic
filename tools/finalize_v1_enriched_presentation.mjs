import fs from "node:fs/promises";
import path from "node:path";
import { createHash } from "node:crypto";
import { pathToFileURL } from "node:url";

const WORKSPACE = "C:\\Users\\DELL\\Documents\\PIC";
const SKILL = "C:\\Users\\DELL\\.codex\\plugins\\cache\\openai-primary-runtime\\presentations\\26.1123.11515\\skills\\presentations";
const PYTHON = "C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\\dependencies\\python\\python.exe";
const SOURCE = path.join(WORKSPACE, "output", "pptx", "SmartGuard_Seance_4_Soutenance_Final.pptx");
const CANDIDATE = path.join(WORKSPACE, ".codex-build", "v1-enrichie", "SmartGuard_Soutenance_V1_Enrichie_Draft.pptx");
const FINAL = path.join(WORKSPACE, "output", "pptx", "SmartGuard_Seance_4_Soutenance_V1_Enrichie_UML_Captures.pptx");
const RECEIPT = path.join(WORKSPACE, ".codex-finalizer", "SmartGuard_Seance_4_Soutenance_V1_Enrichie_UML_Captures.validation.json");

const { finalizePresentation } = await import(pathToFileURL(path.join(SKILL, "container_tools", "artifact_tool_utils.mjs")).href);

await fs.mkdir(path.dirname(FINAL), { recursive: true });
await fs.mkdir(path.dirname(RECEIPT), { recursive: true });

const referenceSha256 = createHash("sha256").update(await fs.readFile(SOURCE)).digest("hex");
const result = await finalizePresentation({
  workspaceDir: WORKSPACE,
  candidatePath: CANDIDATE,
  finalPath: FINAL,
  explicitTotalSlideCount: 15,
  requiredNativeTableOwnerSlides: [],
  requiredNativeChartOwnerSlides: [6],
  nativeChartTargetApplication: "portable",
  materializeLiteralChartWorkbooks: true,
  fontPolicy: {
    basis: "reference",
    families: ["Arial"],
    referencePath: SOURCE,
    referenceSha256,
  },
  pythonExecutable: PYTHON,
  integrityValidatorPath: path.join(SKILL, "container_tools", "inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(SKILL, "container_tools", "inspect_presentation_layout_geometry.py"),
  layoutArgs: [
    "--expected-slide-size-emu", "12192000,6858000",
    "--validate-bullet-geometry",
    "--validate-heading-fit",
  ],
  verifyArtifactToolImport: true,
  receiptPath: RECEIPT,
});

console.log(JSON.stringify({ final: FINAL, receipt: RECEIPT, result }, null, 2));
