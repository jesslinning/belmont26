/**
 * NYRA profile pages for the 2026 Belmont Stakes field.
 */
export const BELMONT_HORSE_URLS = Object.freeze({
  "VITRUVIAN MAN": "https://www.nyra.com/belmont-stakes/racing/belmont-stakes-contenders/vitruvian-man",
  "POWERSHIFT": "https://www.nyra.com/belmont-stakes/racing/belmont-stakes-contenders/powershift",
  "CHIEF WALLABEE": "https://www.nyra.com/belmont-stakes/racing/belmont-stakes-contenders/chief-wallabee",
  "RENEGADE": "https://www.nyra.com/belmont-stakes/racing/belmont-stakes-contenders/renegade",
  "OTTINHO": "https://www.nyra.com/belmont-stakes/racing/belmont-stakes-contenders/ottinho",
  "GROWTH EQUITY": "https://www.nyra.com/belmont-stakes/racing/belmont-stakes-contenders/growth-equity",
  "COMMANDMENT": "https://www.nyra.com/belmont-stakes/racing/belmont-stakes-contenders/commandment",
  "EMERGING MARKET": "https://www.nyra.com/belmont-stakes/racing/belmont-stakes-contenders/emerging-market",
  "GOLDEN TEMPO": "https://www.nyra.com/belmont-stakes/racing/belmont-stakes-contenders/golden-tempo",
});

export function normalizeHorseName(s) {
  return String(s ?? "")
    .trim()
    .split(/\s+/)
    .filter(Boolean)
    .join(" ")
    .toUpperCase();
}

export function getBelmontHorseUrl(horseName) {
  return BELMONT_HORSE_URLS[normalizeHorseName(horseName)] ?? null;
}
