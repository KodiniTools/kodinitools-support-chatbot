/**
 * Erzeugt den Wert für ADMIN_PASSWORD_HASH. Das Passwort wird von der Standardeingabe gelesen,
 * damit es nicht in der Shell-Historie landet:
 *
 *   npm run --silent chat:admin-hash < passwort.txt
 *   printf '%s' 'geheim' | npm run --silent chat:admin-hash
 */
import { hashPassword } from '../chat/admin.js';

async function main(): Promise<void> {
  const chunks: Buffer[] = [];
  for await (const c of process.stdin as AsyncIterable<Buffer>) chunks.push(c);
  const password = Buffer.concat(chunks)
    .toString('utf8')
    .replace(/\r?\n$/, '');
  if (password.length < 12) {
    console.error(
      'Bitte ein Passwort mit mindestens 12 Zeichen über die Standardeingabe übergeben.',
    );
    process.exit(1);
  }
  console.log(hashPassword(password));
}

void main();
