import { useRouter } from "expo-router";
import React from "react";
import { Text, View } from "react-native";
import { Badge, Card, PrimaryButton, Screen, usePalette } from "../../src/components/ui";

export default function WelcomeScreen() {
  const router = useRouter();
  const c = usePalette();

  return (
    <Screen>
      <View style={{ marginTop: 28, gap: 10 }}>
        <Badge label="ADITYA UNIVERSITY • B.TECH R24" tone="accent" />
        <Text style={{ fontSize: 34, fontWeight: "900", color: c.navy, letterSpacing: -0.8 }}>
          EduMitra
        </Text>
        <Text style={{ fontSize: 16, fontWeight: "600", color: c.primary }}>
          Your Academic Journey, Intelligently Guided.
        </Text>
        <Text style={{ fontSize: 14, color: c.textMuted, lineHeight: 20 }}>
          Connect your B.Tech R24 syllabus, CIE/SEE performance, anonymous concept friction, and AI-grounded study guidance in one place.
        </Text>
      </View>

      <Card style={{ gap: 10, marginTop: 8 }}>
        <Text style={{ fontWeight: "800", color: c.text, fontSize: 15 }}>What EduMitra Reveals</Text>
        <Text style={{ color: c.textMuted, fontSize: 13 }}>• Which syllabus concepts are causing repeated errors</Text>
        <Text style={{ color: c.textMuted, fontSize: 13 }}>• Why concepts feel difficult (evidence-backed, not guesswork)</Text>
        <Text style={{ color: c.textMuted, fontSize: 13 }}>• Syllabus-cited step-by-step AI explanations & practice</Text>
        <Text style={{ color: c.textMuted, fontSize: 13 }}>• 160-credit CBCS progress & proctor guidance</Text>
      </Card>

      <View style={{ gap: 10, marginTop: 8 }}>
        <PrimaryButton label="Sign In to EduMitra" onPress={() => router.push("/(auth)/login")} />
        <PrimaryButton
          label="Create Student / Faculty Account"
          variant="outline"
          onPress={() => router.push("/(auth)/register")}
        />
      </View>
    </Screen>
  );
}
