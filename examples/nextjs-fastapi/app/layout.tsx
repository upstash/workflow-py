import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Upstash Workflow with Next.js and FastAPI",
  description: "Start Upstash Workflow runs from a Next.js page.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
