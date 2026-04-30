import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "WIO ODP Map",
  description:
    "Sainte Marie Channel observations from the Ocean Data Platform",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
