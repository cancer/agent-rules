import { readFileSync, writeFileSync } from "node:fs";

const outputArgument = process.argv.find((argument) => argument.startsWith("--outputFile="));
if (outputArgument === undefined) {
	throw new Error("Expected --outputFile=<path>");
}

const outputPath = outputArgument.slice("--outputFile=".length);
const packageJson = JSON.parse(readFileSync("package.json", "utf8"));
const includesE2e = !packageJson.scripts.test.includes("--exclude=e2e/**");
const report = {
  testResults: [{ name: includesE2e ? "e2e/example.test.ts" : "test/unit.test.ts", assertionResults: [] }],
};

writeFileSync(outputPath, JSON.stringify(report));
