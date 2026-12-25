import { useRouter } from "expo-router";
import React, { useState } from "react";
import { Pressable, Text, TextInput, View } from "react-native";
import { Badge, Card, PrimaryButton, Screen, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";
import { useAuthStore } from "../../src/store/authStore";

export default function RegisterScreen() {
  const router = useRouter();
  const c = usePalette();
  const setSession = useAuthStore((s) => s.setSession);

  const [role, setRole] = useState<"student" | "faculty">("student");
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [code, setCode] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleRegister() {
    setError("");
    setLoading(true);
    try {
      const { data } = await api.post("/auth/register", {
        full_name: fullName,
        email,
        password,
        role,
        roll_or_emp_code: code,
      });
      await setSession(data.user, data.access_token, data.refresh_token);
      router.replace(role === "faculty" ? "/(faculty)/dashboard" : "/(student)/dashboard");
    } catch (e: any) {
      setError(e?.response?.data?.error?.message || "Registration failed. Check fields.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <Screen>
      <Badge label="NEW ACCOUNT" tone="accent" />
      <Text style={{ fontSize: 24, fontWeight: "900", color: c.text }}>Join EduMitra</Text>

      <View style={{ flexDirection: "row", gap: 8 }}>
        {(["student", "faculty"] as const).map((r) => (
          <Pressable
            key={r}
            onPress={() => setRole(r)}
            style={{
              flex: 1,
              padding: 12,
              borderRadius: 12,
              alignItems: "center",
              backgroundColor: role === r ? c.primary : c.surface,
              borderWidth: 1,
              borderColor: c.border,
            }}
          >
            <Text style={{ color: role === r ? "#FFF" : c.text, fontWeight: "700", textTransform: "capitalize" }}>
              {r}
            </Text>
          </Pressable>
        ))}
      </View>

      <Card style={{ gap: 10 }}>
        <TextInput
          placeholder="Full Name"
          placeholderTextColor={c.textMuted}
          value={fullName}
          onChangeText={setFullName}
          style={{ borderWidth: 1, borderColor: c.border, borderRadius: 10, padding: 12, color: c.text }}
        />
        <TextInput
          placeholder="University Email"
          placeholderTextColor={c.textMuted}
          autoCapitalize="none"
          value={email}
          onChangeText={setEmail}
          style={{ borderWidth: 1, borderColor: c.border, borderRadius: 10, padding: 12, color: c.text }}
        />
        <TextInput
          placeholder={role === "student" ? "Roll Number (e.g. 24A91A0599)" : "Employee Code (e.g. AU-CSE-201)"}
          placeholderTextColor={c.textMuted}
          value={code}
          onChangeText={setCode}
          style={{ borderWidth: 1, borderColor: c.border, borderRadius: 10, padding: 12, color: c.text }}
        />
        <TextInput
          placeholder="Password (min 8 chars)"
          placeholderTextColor={c.textMuted}
          secureTextEntry
          value={password}
          onChangeText={setPassword}
          style={{ borderWidth: 1, borderColor: c.border, borderRadius: 10, padding: 12, color: c.text }}
        />
        {error ? <Text style={{ color: c.danger, fontSize: 13 }}>{error}</Text> : null}
        <PrimaryButton label="Create Account" onPress={handleRegister} loading={loading} />
      </Card>
    </Screen>
  );
}
