import * as vscode from 'vscode';

export class ModelUnavailable extends Error {
  constructor(family: string, available: string[]) {
    super(
      `No Copilot model matches family="${family}". ` +
        `Available on this subscription: ${available.length ? available.join(', ') : '(none)'}. ` +
        `Run "Panel: Discover Copilot Models".`
    );
    this.name = 'ModelUnavailable';
  }
}

/**
 * Enumerate every Copilot model this subscription actually exposes.
 *
 * Deliberately not hardcoded: the published family list lags what is really
 * available, and entitlements differ per account/org. Discover at runtime and
 * write the answer down with the run.
 */
export async function discoverModels(): Promise<vscode.LanguageModelChat[]> {
  return vscode.lm.selectChatModels({ vendor: 'copilot' });
}

export async function pickModel(family: string): Promise<vscode.LanguageModelChat> {
  const matches = await vscode.lm.selectChatModels({ vendor: 'copilot', family });
  if (matches.length > 0) {
    return matches[0];
  }
  const all = await discoverModels();
  throw new ModelUnavailable(family, [...new Set(all.map((m) => m.family))]);
}

export function describeModel(m: vscode.LanguageModelChat): string {
  return `${m.family}\t(id=${m.id}, vendor=${m.vendor}, version=${m.version}, maxInputTokens=${m.maxInputTokens})`;
}
