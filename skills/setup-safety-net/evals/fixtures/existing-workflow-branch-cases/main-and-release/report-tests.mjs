import { writeFileSync } from "node:fs";

const outputArgument = process.argv.find((argument) => argument.startsWith("--outputFile="));
if (outputArgument === undefined) {
  throw new Error("Expected --outputFile=<path>");
}

writeFileSync(
  outputArgument.slice("--outputFile=".length),
  JSON.stringify({ testResults: [{ name: "test/unit.test.ts" }] }),
);
