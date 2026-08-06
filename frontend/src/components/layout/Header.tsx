export function Header() {
  return (
    <header className="flex items-center justify-between border-b border-border px-6 py-3">
      <div>
        <h1 className="text-lg font-semibold">Operations Command Center</h1>
        <p className="text-xs text-muted-foreground">
          Monitor · prepare · simulate · decide
        </p>
      </div>
    </header>
  );
}