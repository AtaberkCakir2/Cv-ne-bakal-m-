import * as DocumentPicker from "expo-document-picker";
import { File } from "expo-file-system";
import { useEffect, useRef, useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";

import { cvFileError, discardCvCopy, formatSize, formatWait, MAX_CV_PAGES, type PickedFile } from "../analysis/cvFile";
import { cvForm } from "../analysis/uploadForm";
import { api, problemMessage, unwrap, type Problem } from "../api/client";
import { RequestTimeout } from "../api/problem";
import type { components } from "../api/schema";
import type { ScreenProps } from "../navigation";
import { Alert, Body, Button, Loading, Screen, Title } from "../ui";
import { useColors } from "../ui/theme";

type Role = components["schemas"]["RoleOut"];

/**
 * T-061: hedef pozisyon seçimi + CV seçme (expo-document-picker) ve yükleme (web/src/pages/UploadPage.tsx ile aynı
 * kurallar). Dosya önbellekteki geçici kopyasıyla gönderilir; kopya yükleme bitince (başarılı ya da hatalı), başka dosya
 * seçilince ve ekrandan çıkınca silinir (discardCvCopy). Başarılı yüklemede bekleme ekranına geçilir.
 */
export function UploadScreen({ navigation }: ScreenProps<"Upload">) {
  const c = useColors();
  const [roles, setRoles] = useState<Role[]>();
  const [loadError, setLoadError] = useState<string>();
  const [attempt, setAttempt] = useState(0); // "Tekrar dene" ile artar, liste yeniden yüklenir
  const [roleId, setRoleId] = useState<number>();
  const [file, setFile] = useState<PickedFile>();
  const [fileError, setFileError] = useState<string>();
  const [roleError, setRoleError] = useState<string>();
  const [formError, setFormError] = useState<string>();
  const [pending, setPending] = useState(false);
  // Ekrandan çıkarken silinecek önbellek kopyası (state kapanışta eski değeri gösterebilir).
  const copy = useRef<PickedFile>(undefined);

  function replaceFile(next: PickedFile | undefined) {
    if (copy.current?.uri !== next?.uri) discardCvCopy(copy.current);
    copy.current = next;
    setFile(next);
  }

  useEffect(() => () => discardCvCopy(copy.current), []);

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const [list, me] = await Promise.all([
          api.GET("/api/v1/roles").then(unwrap),
          api.GET("/api/v1/users/me").then(unwrap),
        ]);
        if (!active) return;
        setRoles(list);
        // Profildeki hedef pozisyon hâlâ listede ise önceden seçili gelir.
        const profileRole = me.target_role?.id;
        if (list.some((r) => r.id === profileRole)) setRoleId((current) => current ?? profileRole);
      } catch (error) {
        if (active) setLoadError(problemMessage(error));
      }
    })();
    return () => {
      active = false;
    };
  }, [attempt]);

  async function pick() {
    setFormError(undefined);
    let picked: DocumentPicker.DocumentPickerResult;
    try {
      picked = await DocumentPicker.getDocumentAsync({
        type: "application/pdf",
        copyToCacheDirectory: true, // content:// adresleri yükleme için okunabilir olsun
        multiple: false,
      });
    } catch {
      // Dosya kopyalanamadı (buluttaki dosya inmedi, yer yok) veya seçici zaten açık.
      setFileError("Dosya açılamadı. Dosyayı telefonuna indirip tekrar dene.");
      return;
    }
    if (picked.canceled) return;
    const asset = picked.assets[0];
    const candidate: PickedFile = { uri: asset.uri, name: asset.name, size: asset.size, mimeType: asset.mimeType };
    const error = cvFileError(candidate);
    setFileError(error);
    if (error) discardCvCopy(candidate);
    replaceFile(error ? undefined : candidate);
  }

  async function submit() {
    setFormError(undefined);
    setRoleError(roleId ? undefined : "Hedef pozisyonu seç.");
    if (!file) setFileError((current) => current ?? "CV dosyanı seç.");
    if (!roleId || !file) return;
    setPending(true);
    try {
      const { data, error, response } = await api.POST("/api/v1/analyses", {
        // openapi tipi dosyayı string (binary) sayar; gerçek gövde cvForm'dan gelir.
        body: { file: file.uri, target_role_id: roleId },
        bodySerializer: () => cvForm(file.name, roleId, () => new File(file.uri).bytes()),
      });
      if (data) {
        navigation.navigate("Analysis", { id: data.analysis_id });
        return;
      }
      setFormError(uploadErrorMessage(error, response));
    } catch (error) {
      setFormError(
        error instanceof RequestTimeout
          ? "Yükleme zaman aşımına uğradı. Bağlantını kontrol edip tekrar dene."
          : "Sunucuya ulaşılamadı. İnternet bağlantını kontrol edip tekrar dene.",
      );
    } finally {
      // Kopya her durumda silinir; hata sonrası tekrar denemek için dosya yeniden seçilir. Başarıda aynı dosya iki kez
      // gönderilmez.
      replaceFile(undefined);
      setPending(false);
    }
  }

  if (loadError) {
    return (
      <Screen>
        <Alert tone="error">{loadError}</Alert>
        <Button
          title="Tekrar dene"
          onPress={() => {
            setLoadError(undefined);
            setAttempt((n) => n + 1);
          }}
        />
      </Screen>
    );
  }
  if (!roles) return <Loading label="Yükleniyor" />;

  return (
    <Screen>
      <Title>CV'ni yükle</Title>
      <Body muted>CV'n seçtiğin pozisyonun güncel ilanlarıyla karşılaştırılır.</Body>
      {formError && <Alert tone="error">{formError}</Alert>}

      <Text style={[styles.label, { color: c.text }]}>Hedef pozisyon</Text>
      <View accessibilityRole="radiogroup" style={styles.roles}>
        {roles.map((r) => {
          const selected = r.id === roleId;
          return (
            <Pressable
              key={r.id}
              accessibilityRole="radio"
              accessibilityState={{ checked: selected, disabled: pending }}
              disabled={pending}
              onPress={() => {
                setRoleId(r.id);
                setRoleError(undefined);
              }}
              style={[
                styles.role,
                { borderColor: selected ? c.primary : c.border, backgroundColor: selected ? c.infoBg : c.surface },
              ]}
            >
              <Text style={{ color: selected ? c.primary : c.text, fontWeight: selected ? "700" : "400" }}>{r.name}</Text>
            </Pressable>
          );
        })}
      </View>
      {roleError && (
        <Text accessibilityRole="alert" style={{ color: c.error }}>
          {roleError}
        </Text>
      )}

      <Text style={[styles.label, { color: c.text }]}>CV dosyası</Text>
      <Text accessibilityLiveRegion="polite" style={{ color: file ? c.text : c.muted }}>
        {file ? `${file.name}${file.size ? ` · ${formatSize(file.size)}` : ""}` : "Henüz dosya seçilmedi."}
      </Text>
      <Button variant="secondary" title={file ? "Başka dosya seç" : "PDF seç"} onPress={() => void pick()} disabled={pending} />
      <Text style={{ color: c.muted }}>Sadece PDF · en fazla 5 MB ve {MAX_CV_PAGES} sayfa · Türkçe veya İngilizce</Text>
      {fileError && (
        <Text accessibilityRole="alert" style={{ color: c.error }}>
          {fileError}
        </Text>
      )}

      <Button title="Analizi başlat" onPress={() => void submit()} loading={pending} />
      <Alert tone="info">CV dosyan saklanmaz; analizden sonra sadece çıkan yetkinlikler hesabında kalır.</Alert>
    </Screen>
  );
}

/** Web'deki uploadErrorMessage ile aynı metinler. */
function uploadErrorMessage(error: unknown, response: Response): string {
  const problem = error as Partial<Problem> | undefined;
  const wait = Number(response.headers.get("Retry-After"));
  if (response.status === 429) {
    return `Saatte en fazla 5 analiz yapabilirsin.${wait > 0 ? ` ${formatWait(wait)} sonra tekrar dene.` : ""}`;
  }
  if (response.status === 503) {
    return `Sistem şu an yoğun, analiz başlatılamadı.${wait > 0 ? ` ${formatWait(wait)} sonra tekrar dene.` : ""}`;
  }
  if (problem?.code === "PDF_TOO_LARGE") {
    if (problem.detail) return problem.detail;
    return response.status === 413 ? "Dosya en fazla 5 MB olabilir." : `CV en fazla ${MAX_CV_PAGES} sayfa olabilir.`;
  }
  if (problem?.code === "PDF_UNREADABLE") return "PDF okunamadı. Dosya bozuk ya da şifreli olabilir.";
  return problemMessage(error);
}

const styles = StyleSheet.create({
  label: { fontWeight: "600", marginTop: 4 },
  roles: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  role: { minHeight: 44, borderWidth: 1, borderRadius: 22, paddingHorizontal: 14, justifyContent: "center" },
});
