import type { Metadata } from "next";
import { Navbar } from "@/components/Navbar";
import "./globals.css";

export const metadata: Metadata = {
  title: "Games Centre — Classic Python Games Platform",
  description:
    "Play Snake, Game of Life, Order & Chaos, Connect Four, Hangman, Scramble, and Ships Battlefield powered by original Python algorithms.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="min-h-full flex flex-col bg-slate-950 text-slate-100 font-sans">
        <Navbar />
        <main className="flex-1">{children}</main>
        <footer className="border-t border-slate-800/80 py-6 text-center text-xs text-slate-500">
          Games Centre · Modular Monolith (Next.js + FastAPI) · Anonymous Game Sessions
        </footer>
      </body>
    </html>
  );
}
