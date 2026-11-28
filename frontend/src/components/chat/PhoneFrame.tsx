import type { ReactNode } from "react";

export function PhoneFrame({ children }: { children: ReactNode }) {
  return (
    <div className="phone" data-testid="phone-frame">
      {children}
    </div>
  );
}
