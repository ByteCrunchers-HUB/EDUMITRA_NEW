import React from "react";
import {
  ActivityIndicator,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
  ViewStyle,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { PALETTES } from "../theme/tokens";
import { useAuthStore } from "../store/authStore";

export function usePalette() {
  const theme = useAuthStore((s) => s.theme);
  return PALETTES[theme];
}

export function Screen({
  children,
  scroll = true,
}: {
  children: React.ReactNode;
  scroll?: boolean;
}) {
  const c = usePalette();
  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: c.bg }}>
      {scroll ? (
        <ScrollView contentContainerStyle={{ padding: 16, gap: 14, paddingBottom: 32 }}>
          {children}
        </ScrollView>
      ) : (
        <View style={{ flex: 1, padding: 16 }}>{children}</View>
      )}
    </SafeAreaView>
  );
}

export function Card({
  children,
  style,
}: {
  children: React.ReactNode;
  style?: ViewStyle;
}) {
  const c = usePalette();
  return (
    <View
      style={[
        {
          backgroundColor: c.surface,
          borderRadius: 16,
          padding: 16,
          borderWidth: 1,
          borderColor: c.border,
          shadowColor: "#0B1D3A",
          shadowOpacity: 0.06,
          shadowRadius: 10,
          shadowOffset: { width: 0, height: 3 },
          elevation: 2,
        },
        style,
      ]}
    >
      {children}
    </View>
  );
}

export function Badge({
  label,
  tone = "primary",
}: {
  label: string;
  tone?: "primary" | "accent" | "danger" | "warning" | "success";
}) {
  const c = usePalette();
  const bgMap = {
    primary: c.primary + "1A",
    accent: c.accent + "1A",
    danger: c.danger + "1A",
    warning: c.warning + "1A",
    success: c.success + "1A",
  };
  return (
    <View
      style={{
        alignSelf: "flex-start",
        backgroundColor: bgMap[tone],
        paddingHorizontal: 10,
        paddingVertical: 4,
        borderRadius: 999,
      }}
    >
      <Text style={{ color: c[tone], fontSize: 12, fontWeight: "700" }}>{label}</Text>
    </View>
  );
}

export function PrimaryButton({
  label,
  onPress,
  loading,
  variant = "primary",
}: {
  label: string;
  onPress: () => void;
  loading?: boolean;
  variant?: "primary" | "accent" | "outline";
}) {
  const c = usePalette();
  const isOutline = variant === "outline";
  return (
    <Pressable
      onPress={onPress}
      disabled={loading}
      style={({ pressed }) => [
        {
          backgroundColor: isOutline ? "transparent" : variant === "accent" ? c.accent : c.primary,
          borderWidth: isOutline ? 1.5 : 0,
          borderColor: c.primary,
          borderRadius: 12,
          paddingVertical: 13,
          paddingHorizontal: 18,
          alignItems: "center",
          opacity: pressed || loading ? 0.78 : 1,
        },
      ]}
    >
      {loading ? (
        <ActivityIndicator color={isOutline ? c.primary : "#FFF"} />
      ) : (
        <Text
          style={{
            color: isOutline ? c.primary : "#FFFFFF",
            fontSize: 15,
            fontWeight: "700",
          }}
        >
          {label}
        </Text>
      )}
    </Pressable>
  );
}

export function SectionTitle({ title, subtitle }: { title: string; subtitle?: string }) {
  const c = usePalette();
  return (
    <View style={{ gap: 2 }}>
      <Text style={[styles.h2, { color: c.text }]}>{title}</Text>
      {subtitle ? <Text style={{ color: c.textMuted, fontSize: 13 }}>{subtitle}</Text> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  h2: { fontSize: 18, fontWeight: "800", letterSpacing: -0.3 },
});
