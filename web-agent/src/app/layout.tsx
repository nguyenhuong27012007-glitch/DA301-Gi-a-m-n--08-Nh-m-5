import type { Metadata } from "next";
import "./globals.css";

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
      <body className="min-h-screen bg-slate-50 text-slate-900">{children}</body>
    </html>
  );
}
