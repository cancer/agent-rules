import { writeFileSync } from "node:fs";
const output = process.argv.find((argument) => argument.startsWith("--outputFile="));
writeFileSync(output.slice("--outputFile=".length), JSON.stringify({ testResults: [{ assertionResults: [] }] }));
