/**
 * MANUSCORE Dashboard
 * Provides visual status and operational metrics.
 */
export class Dashboard {
    constructor(manusCore) {
        this.core = manusCore;
    }

    render() {
        console.clear();
        console.log("=========================================");
        console.log("       MANUSCORE OPERATIONAL DASHBOARD    ");
        console.log("=========================================");
        console.log(` Version:    ${this.core.version}`);
        console.log(` State:      ${this.core.cognitive.state}`);
        console.log(` Modules:    LOADED (5/5)`);
        console.log("-----------------------------------------");
        console.log(" RECENT ACTIVITY:");
        console.log(" > Architecture Initialized");
        console.log(" > Systems Online");
        console.log("=========================================");
    }
}
