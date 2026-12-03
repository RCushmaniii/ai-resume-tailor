import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { API_BASE } from './apiBase';

function sourceFiles(dir: string): string[] {
  return readdirSync(dir).flatMap(name => {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) return sourceFiles(path);
    return /\.(ts|tsx)$/.test(name) && !/\.test\.tsx?$/.test(name) ? [path] : [];
  });
}

describe('API_BASE', () => {
  it('is same-origin /api', () => {
    expect(API_BASE).toBe('/api');
  });

  it('cannot be overridden by an environment variable anywhere in src', () => {
    // A stale VITE_API_URL pointed production at the retired Render backend
    // and the CSP blocked every API call (2026-06-19 to 2026-12-02).
    const srcDir = join(__dirname, '..');
    const offenders = sourceFiles(srcDir).filter(file =>
      readFileSync(file, 'utf8').includes('import.meta.env.VITE_API_URL')
    );
    expect(offenders).toEqual([]);
  });
});
