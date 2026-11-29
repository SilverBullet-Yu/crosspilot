const EMAIL_RE = /\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b/i
const PHONE_RE = /(?<!\d)(?:\+|00)\d[\d\s().-]{7,}\d/
const DE_STREET_RE = /\b[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß-]*(?:straße|strasse|str\.|weg|platz|allee|gasse|ring)\s+\d+[a-z]?\b/i
const DE_POSTAL_CITY_RE = /\b\d{5}\s+[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß-]+(?:\s+[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß-]+)?\b/
const SELF_NAME_RE = /\b(?:ich heiße|ich heisse|mein name ist)\s+[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß-]+(?:\s+[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß-]+)+/i

export function containsPii(text: string): boolean {
  return [EMAIL_RE, PHONE_RE, DE_STREET_RE, DE_POSTAL_CITY_RE, SELF_NAME_RE].some((pattern) => pattern.test(text))
}
