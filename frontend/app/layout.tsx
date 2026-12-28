import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "FinTec Mayor | Tu espacio financiero",
  description:
    "Gestiona tus productos financieros y recibe orientación personalizada.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="es">
      <body>{children}</body>
    </html>
  );
}
