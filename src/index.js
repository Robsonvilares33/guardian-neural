/**
 * MANUSCORE - Main Entry Point
 */
import 'dotenv/config';
import { CognitiveCore } from './core/cognitive.js';
import { OperationalCore } from './core/operational.js';
import { ProgrammingCore } from './core/programming.js';
import { OrchestrationCore } from './core/orchestration.js';
import { LearningCore } from './core/learning.js';
import { Dashboard } from './core/dashboard.js';

class ManusCore {
    constructor() {
        this.cognitive = new CognitiveCore();
        this.operational = new OperationalCore();
        this.programming = new ProgrammingCore();
        this.orchestration = new OrchestrationCore();
        this.learning = new LearningCore();
        this.dashboard = new Dashboard(this);
        this.version = "0.1.0";
    }

    async initialize() {
        this.cognitive.updateState("ACTIVE");
        await this.operational.logAction("INITIALIZATION", { version: this.version });

        this.dashboard.render();
        console.log("MANUSCORE is now online and monitoring.");
    }

    async runTask(taskDescription) {
        const plan = await this.cognitive.plan(taskDescription);
        await this.operational.logAction("TASK_STARTED", { task: taskDescription });

        // Simulate multi-module orchestration
        const code = await this.programming.generateCode(taskDescription);
        await this.orchestration.integrateTool("NODEJS");

        await this.learning.recordResult(taskDescription, "SUCCESS_SIMULATED");
        await this.operational.logAction("TASK_COMPLETED", { task: taskDescription });

        this.dashboard.render();
        return { status: "COMPLETED", plan, code };
    }
}

const instance = new ManusCore();
await instance.initialize();

// Initial self-test
await instance.runTask("System Initialization Self-Test");

export default instance;
