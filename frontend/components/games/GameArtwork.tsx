import { fieldStyle, gameTheme } from "@/features/games/theme";

const SIZES = {
  sm: ["h-10 w-10 rounded-2xl", "h-5 w-5"],
  md: ["h-12 w-12 rounded-2xl", "h-6 w-6"],
  lg: ["h-16 w-16 rounded-3xl", "h-8 w-8"],
} as const;

export function GameEmblem({ slug, size = "md" }: { slug: string; size?: keyof typeof SIZES }) {
  const Icon = gameTheme(slug).icon;
  const [box, icon] = SIZES[size];
  return (
    <span aria-hidden className={`${box} field flex shrink-0 items-center justify-center`} style={fieldStyle(slug)}>
      <Icon className={icon} />
    </span>
  );
}
