import { readFileSync } from 'node:fs';

const basil = JSON.parse(readFileSync(new URL('./basil.tmLanguage.json', import.meta.url), 'utf8'));

export default {
  shiki: { langs: [{ ...basil, name: 'basil' }] },
};
