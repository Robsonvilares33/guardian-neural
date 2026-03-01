/**
 * MANUSCORE Operational Core
 * Responsible for command execution, file management, and system interaction.
 */
import { exec } from 'child_process';
import { promisify } from 'util';
import fs from 'fs/promises';
import path from 'path';

const execAsync = promisify(exec);

export class OperationalCore {
    constructor() {
        this.name = "MANUSCORE Operational Core";
        this.logPath = path.join(process.cwd(), 'logs', 'manuscore.log');
    }

    async executeCommand(command, cwd = process.cwd()) {
        console.log(`[OperationalCore] Executing: ${command}`);
        try {
            const { stdout, stderr } = await execAsync(command, { cwd });
            return { success: true, stdout, stderr };
        } catch (error) {
            console.error(`[OperationalCore] Error executing command: ${error.message}`);
            return { success: false, error: error.message };
        }
    }

    async logAction(action, details) {
        const timestamp = new Date().toISOString();
        const logEntry = `[${timestamp}] ${action}: ${JSON.stringify(details)}\n`;
        try {
            await fs.appendFile(this.logPath, logEntry);
        } catch (error) {
            console.error(`[Logger] Failed to write to log file: ${error.message}`);
        }
        console.log(`[Logger] ${logEntry.trim()}`);
    }
}
