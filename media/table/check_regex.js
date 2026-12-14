// Usage: node check_regex.js REGEX_FILE VECTORS_FILE
// Prints a summary to stdout and each mismatching input (JSON-escaped) to stderr.
// Exits 1 if there is a mismatch.
const fs = require("fs");

const [regexFile, vectorsFile] = process.argv.slice(2);
const source = fs.readFileSync(regexFile, "utf8").trim();
// ECMAScript: ^ and $ without the m flag match only the start and end of the whole string.
const regex = new RegExp(source);
const vectors = JSON.parse(fs.readFileSync(vectorsFile, "utf8"));

let bad = 0;
for (const c of vectors.parse) {
  const expected = !("error" in c);
  if (regex.test(c.input) !== expected) {
    bad += 1;
    console.error(JSON.stringify(c.input));
  }
}
console.log(`node ${process.version}: ${vectors.parse.length} parse vectors, ${bad} mismatches`);
process.exit(bad ? 1 : 0);
