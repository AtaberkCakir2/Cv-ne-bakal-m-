import { Component, type ReactNode } from "react";

import { Alert, Body, Button, Screen, Title } from "./index";

/**
 * Bir ekran çizilirken beklenmedik hata olursa uygulama boş ekranda kalmaz veya kapanmaz; kullanıcı yeniden deneyebilir.
 * Hata ayrıntısı gösterilmez ve bir yere gönderilmez (içinde analiz bilgisi olabilir).
 */
export class ErrorBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <Screen>
        <Title>Bir şeyler ters gitti</Title>
        <Alert tone="error">Ekran açılamadı. Tekrar dene; sürerse uygulamayı kapatıp yeniden aç.</Alert>
        <Body muted>Analizlerin hesabında duruyor, kaybolmadı.</Body>
        <Button title="Tekrar dene" onPress={() => this.setState({ failed: false })} />
      </Screen>
    );
  }
}
