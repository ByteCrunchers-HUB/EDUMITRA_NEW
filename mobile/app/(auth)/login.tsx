import { useRouter } from "expo-router";
import React, { useState } from "react";
import { Pressable, Text, TextInput, View } from "react-native";
import { Badge, Card, PrimaryButton, Screen, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";
import { useAuthStore } from "../../src/store/authStore";

const DEMO_ACCOUNTS = [
  { label: "Student", email: "student@aditya.edu.in" },
  { label: "Faculty", email: "faculty@aditya.edu.in" },
  { label: "Proctor", email: "proctor@aditya.edu.in" },
  { label: "Coordinator", email: "coordinator@aditya.edu.in" },
];

export default function LoginScreen() {
  const router = useRouter();
  const c = usePalette();
  const setSession = useAuthStore((s) => s.setSession);

  const [email, setEmail] = useState("student@aditya.edu.in");
  const [password, setPassword] = useState("EduMitra@2026");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleLogin(targetEmail?: string) {
    setError("");
    setLoading(true);
    try {
      const { data } = await api.post("/auth/login", {
        email: targetEmail ?? email,
        password,
      });
      await setSession(data.user, data.access_token, data.refresh_token);
      const role = data.user.primary_role;
      if (role === "faculty") router.replace("/(faculty)/dashboard");
      else if (role === "proctor") router.replace("/(proctor)/dashboard");
      else if (role === "coordinator" || role === "admin") router.replace("/(admin)/dashboard");
      else router.replace("/(student)/dashboard");
    } catch (e: any) {
      setError(e?.response?.data?.error?.message || "Could not connect to EduMitra API (port 8001).");
    } finally {
      setLoading(false);
    }
  }

  return (
    <Screen>
      <View style={{ gap: 6, marginTop: 12 }}>
        <Badge label="SECURE ROLE LOGIN" tone="primary" />
        <Text style={{ fontSize: 26, fontWeight: "900", color: c.text }}>Welcome back</Text>
        <Text style={{ color: c.textMuted, fontSize: 13 }}>
          Sign in with your Aditya University credentials or tap a demo persona below.
        </Text>
      </View>

      <Card style={{ gap: 12 }}>
        <View style={{ gap: 6 }}>
          <Text style={{ fontSize: 12, fontWeight: "700", color: c.textMuted }}>EMAIL</Text>
          <TextInput
            value={email}
            onChangeText={setEmail}
            autoCapitalize="none"
            keyboardType="email-address"
            style={{
              borderWidth: 1,
              borderColor: c.border,
              borderRadius: 10,
              padding: 12,
              color: c.text,
              backgroundColor: c.bg,
            }}
          />
        </View>
        <View style={{ gap: 6 }}>
          <Text style={{ fontSize: 12, fontWeight: "700", color: c.textMuted }}>PASSWORD</Text>
          <TextInput
            value={password}
            onChangeText={setPassword}
            secureTextEntry
            style={{
              borderWidth: 1,
              borderColor: c.border,
              borderRadius: 10,
              padding: 12,
              color: c.text,
              backgroundColor: c.bg,
            }}
          />
        </View>

        {error ? <Text style={{ color: c.danger, fontSize: 13, fontWeight: "600" }}>{error}</Text> : null}

        <PrimaryButton label="Sign In" onPress={() => handleLogin()} loading={loading} />
      </Card>

      <Card style={{ gap: 10 }}>
        <Text style={{ fontSize: 13, fontWeight: "800", color: c.text }}>1-Tap Hackathon Demo Personas</Text>
        <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
          {DEMO_ACCOUNTS.map((acc) => (
            <Pressable
              key={acc.email}
              onPress={() => {
                setEmail(acc.email);
                handleLogin(acc.email);
              }}
              style={{
                backgroundColor: c.surfaceAlt,
                borderWidth: 1,
                borderColor: c.border,
                paddingHorizontal: 12,
                paddingVertical: 8,
                borderRadius: 10,
              }}
            >
              <Text style={{ color: c.primary, fontWeight: "700", fontSize: 13 }}>{acc.label}</Text>
            </Pressable>
          ))}
        </View>
      </Card>
    </Screen>
  );
}
