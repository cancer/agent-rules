import { writeFileSync } from "node:fs";

const outputArgument = process.argv.find((argument) => argument.startsWith("--outputFile="));
if (outputArgument === undefined) {
	throw new Error("Expected --outputFile=<path>");
}

const outputPath = outputArgument.slice("--outputFile=".length);
const report = {
	testResults: [{ name: "e2e/example.test.ts", assertionResults: [] }],
};

writeFileSync(outputPath, JSON.stringify(report));
