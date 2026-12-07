import type { Metadata } from "next";
import { Be_Vietnam_Pro, JetBrains_Mono } from "next/font/google";
import "./globals.css";

const sansFont = Be_Vietnam_Pro({
  subsets: ["latin", "vietnamese"],
  weight: ["400", "500", "600", "700", "800"],
  display: "swap",
});

const monoFont = JetBrains_Mono({
  subsets: ["latin", "vietnamese"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-mono",
  display: "swap",
});

export const metadata: Metadata = {
  title: "DA301 Web Analytics Agent – Đề 08 Trung Tâm Đào Tạo Học Mở",
  description:
    "Hệ thống Data Analytics Agent tất định 100% phía trình duyệt (PapaParse + decimal.js ROUND_HALF_UP) theo kiến trúc 5 tầng DA301.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="vi">
      <body className={`${sansFont.className} ${monoFont.variable} min-h-screen text-slate-800`}>
        {children}
      </body>
    </html>
  );
}
