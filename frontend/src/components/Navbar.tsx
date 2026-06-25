import { HealthIndicator } from "./HealthIndicator";

interface NavbarProps {
  title: string;
}

export function Navbar({ title }: NavbarProps) {
  return (
    <header className="flex h-14 items-center justify-between border-b border-border px-6">
      <h2 className="text-base font-semibold">{title}</h2>
      <HealthIndicator />
    </header>
  );
}
