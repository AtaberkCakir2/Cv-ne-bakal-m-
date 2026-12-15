import { Alert, Linking } from "react-native";

/** Bağlantıyı tarayıcıda açar; açacak uygulama yoksa sessizce kalmak yerine adresi gösterir. */
export function openLink(url: string): void {
  Linking.openURL(url).catch(() => Alert.alert("Bağlantı açılamadı", `Tarayıcında açmayı dene:\n${url}`));
}
