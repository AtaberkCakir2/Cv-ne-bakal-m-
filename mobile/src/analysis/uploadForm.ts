/**
 * CV yükleme formu. Expo'nun `fetch`'i React Native'e özgü `{uri, name, type}` dosya parçasını göndermez
 * ("Unsupported FormDataPart implementation"); parçanın `bytes()` vermesi gerekir. Dosya ancak gönderilirken okunur.
 */
export function cvForm(name: string, roleId: number, readBytes: () => Promise<Uint8Array>): FormData {
  const form = new FormData();
  form.append("file", { name, type: "application/pdf", bytes: readBytes } as unknown as Blob);
  form.append("target_role_id", String(roleId));
  return form;
}
