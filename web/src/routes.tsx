import { createBrowserRouter } from "react-router-dom";

import { RequireAuth } from "./auth/RequireAuth";
import { Layout } from "./components/Layout";
import { AnalysisPage } from "./pages/AnalysisPage";
import { ForgotPasswordPage } from "./pages/auth/ForgotPasswordPage";
import { LoginPage } from "./pages/auth/LoginPage";
import { RegisterPage } from "./pages/auth/RegisterPage";
import { ResetPasswordPage } from "./pages/auth/ResetPasswordPage";
import { VerifyEmailPage } from "./pages/auth/VerifyEmailPage";
import { DesignSystemPage } from "./pages/DesignSystemPage";
import { HistoryPage } from "./pages/HistoryPage";
import { HomePage } from "./pages/HomePage";
import { NotFoundPage } from "./pages/NotFoundPage";
import { ProfilePage } from "./pages/ProfilePage";
import { StatusPage } from "./pages/StatusPage";
import { UploadPage } from "./pages/UploadPage";

/**
 * Ekranlar web/prototip (T-021 wireframe) ile aynı adları kullanır. E-posta bağlantılarının yolları
 * (/e-posta-dogrula, /sifre-sifirla) backend ile aynı olmalı (backend/app/services/auth.py).
 * Electron aynı yönlendiriciyi app://careerai/ üzerinden kullanır (web/desktop/main.cjs).
 */
export const router = createBrowserRouter([
  {
    path: "/",
    element: <Layout />,
    children: [
      { index: true, element: <HomePage /> },
      { path: "giris", element: <LoginPage /> },
      { path: "kayit", element: <RegisterPage /> },
      { path: "sifremi-unuttum", element: <ForgotPasswordPage /> },
      { path: "sifre-sifirla", element: <ResetPasswordPage /> },
      { path: "e-posta-dogrula", element: <VerifyEmailPage /> },
      {
        element: <RequireAuth />,
        children: [
          { path: "yukle", element: <UploadPage /> },
          { path: "analiz/:id", element: <AnalysisPage /> },
          { path: "gecmis", element: <HistoryPage /> },
          { path: "profil", element: <ProfilePage /> },
        ],
      },
      // Geliştirici sayfaları: adresle açılır, menüde sadece geliştirme sunucusunda görünür (Layout).
      { path: "durum", element: <StatusPage /> },
      { path: "tasarim", element: <DesignSystemPage /> },
      { path: "*", element: <NotFoundPage /> },
    ],
  },
]);
