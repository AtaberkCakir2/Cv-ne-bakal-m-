import { Link, Navigate } from "react-router-dom";

import { useSession } from "../auth/useSession";
import { Card } from "../ui";

/**
 * Ana sayfa. Tanıtım sitesindeki "Uygulamaya git" bağlantısı buraya gelir (karar #42); beta katılımcısının ilk
 * gördüğü ekran (G1: kayıt). Oturum açıksa doğrudan CV yükleme ekranına geçilir.
 */
export function HomePage() {
  const session = useSession();
  if (session) return <Navigate to="/yukle" replace />;

  return (
    <Card title="Cv'ne Bakalım!" headingLevel={1} className="narrow-card">
      <div className="stack">
        <p>
          CV'ni hedeflediğin pozisyonun güncel iş ilanlarıyla karşılaştırır, eksik yetkinliklerini ve bunları kapatacak
          kaynakları gösterir.
        </p>
        <p className="muted">CV dosyan saklanmaz; analizden sonra sadece çıkan yetkinlikler hesabında kalır.</p>
        <div className="row">
          <Link className="btn" to="/kayit">
            Kayıt ol
          </Link>
          <Link className="btn btn--secondary" to="/giris">
            Giriş yap
          </Link>
        </div>
      </div>
    </Card>
  );
}
