/**
 * What to call each person on a small screen: the first name, with a last initial when two share it.
 */
export function shortNames(people: { id: string; display_name: string }[]): Record<string, string> {
  const parts = people.map((p) => p.display_name.trim().split(/\s+/));
  const count = (values: string[], value: string) => values.filter((v) => v === value).length;
  const first = parts.map((p) => p[0] ?? "");
  const initialled = parts.map((p) => (p.length > 1 ? `${p[0]} ${p[p.length - 1][0]}.` : (p[0] ?? "")));
  return Object.fromEntries(
    people.map((person, i) => {
      if (count(first, first[i]) === 1) return [person.id, first[i]];
      if (count(initialled, initialled[i]) === 1) return [person.id, initialled[i]];
      return [person.id, person.display_name.trim()];
    })
  );
}
