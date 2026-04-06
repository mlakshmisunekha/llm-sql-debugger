import * as vscode from "vscode";

const API_BASE = "http://localhost:8000";

export function activate(context: vscode.ExtensionContext) {
  const disposable = vscode.commands.registerCommand(
    "llm-sql-debugger.debugQuery",
    async () => {
      const editor = vscode.window.activeTextEditor;
      if (!editor) {
        vscode.window.showErrorMessage("No active editor.");
        return;
      }

      const query = editor.document.getText(editor.selection) || editor.document.getText();
      if (!query.trim()) {
        vscode.window.showErrorMessage("No SQL query found.");
        return;
      }

      const errorMessage = await vscode.window.showInputBox({
        prompt: "Paste the error message from your database",
        placeHolder: "e.g. Column 'revenue' is invalid in the HAVING clause...",
      });

      if (!errorMessage) return;

      const dialect = (await vscode.window.showQuickPick(
        ["snowflake", "postgresql", "mysql", "sqlserver", "bigquery", "generic"],
        { placeHolder: "Select SQL dialect" }
      )) ?? "generic";

      await vscode.window.withProgress(
        { location: vscode.ProgressLocation.Notification, title: "Debugging SQL..." },
        async () => {
          try {
            const response = await fetch(`${API_BASE}/api/debug`, {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ query, error_message: errorMessage, dialect }),
            });

            if (!response.ok) throw new Error(await response.text());

            const result = await response.json();
            showResultPanel(result);
          } catch (err) {
            vscode.window.showErrorMessage(`SQL Debugger error: ${err}`);
          }
        }
      );
    }
  );

  context.subscriptions.push(disposable);
}

function showResultPanel(result: any) {
  const panel = vscode.window.createWebviewPanel(
    "sqlDebugger",
    "SQL Debugger Result",
    vscode.ViewColumn.Beside,
    { enableScripts: false }
  );

  panel.webview.html = `
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        body { font-family: var(--vscode-font-family); padding: 20px; color: var(--vscode-foreground); }
        h2 { color: var(--vscode-textLink-foreground); }
        pre { background: var(--vscode-textCodeBlock-background); padding: 12px; border-radius: 4px; overflow-x: auto; }
        .section { margin-bottom: 24px; }
        .label { font-weight: bold; text-transform: uppercase; font-size: 11px; letter-spacing: 0.05em; opacity: 0.7; margin-bottom: 6px; }
        .explanation { line-height: 1.6; }
      </style>
    </head>
    <body>
      <h2>SQL Debug Result</h2>
      <div class="section">
        <div class="label">What went wrong</div>
        <div class="explanation">${escapeHtml(result.explanation)}</div>
      </div>
      <div class="section">
        <div class="label">Fixed Query</div>
        <pre>${escapeHtml(result.fixed_query)}</pre>
      </div>
      <div class="section">
        <div class="label">What changed</div>
        <div class="explanation">${escapeHtml(result.changes)}</div>
      </div>
    </body>
    </html>
  `;
}

function escapeHtml(str: string): string {
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

export function deactivate() {}
