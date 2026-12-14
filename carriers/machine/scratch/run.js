// Run the C3L Scratch project headlessly with scratch-vm.
// Usage: node run.js project.sb3 cases.json   (cases.json: [[input, expected result], ...])
// scratch-vm must be installed where node can find it (npm install scratch-vm).
const fs = require('fs');
const VirtualMachine = require('scratch-vm');

async function main () {
    const [, , sb3Path, casesPath] = process.argv;
    const cases = JSON.parse(fs.readFileSync(casesPath, 'utf8'));
    const vm = new VirtualMachine();
    await vm.loadProject(fs.readFileSync(sb3Path));
    // Headless: nothing has set the step time, and the sequencer does no work without one.
    vm.runtime.currentStepTime = 1000 / 30;
    const stage = vm.runtime.getTargetForStage();
    const score = stage.lookupVariableByNameAndType('score', '');
    const result = stage.lookupVariableByNameAndType('result', '');
    if (!score || !result) throw new Error('variables score and result not found');
    let failures = 0;
    for (const [input, expected] of cases) {
        score.value = input;
        result.value = -1;
        vm.greenFlag();
        let guard = 0;
        while (vm.runtime.threads.length > 0 && guard++ < 1000) vm.runtime._step();
        if (vm.runtime.threads.length > 0) throw new Error('script did not finish');
        if (Number(result.value) !== expected) {
            console.log(`FAIL input ${JSON.stringify(input)}: result ${result.value}, expected ${expected}`);
            failures++;
        }
    }
    console.log(`scratch: ${cases.length} cases through scratch-vm, ${failures} failures`);
    process.exit(failures ? 1 : 0);
}

main().catch(err => {
    console.error(err);
    process.exit(2);
});
