import { Redirect } from "expo-router";
import React from "react";
import { ActivityIndicator, View } from "react-native";
import { useAuthStore } from "../src/store/authStore";

export default function Index() {
  const { user, hydrated } = useAuthStore();

  if (!hydrated) {
    return (
      <View style={{ flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: "#0B1D3A" }}>
        <ActivityIndicator size="large" color="#14B8A6" />
      </View>
    );
  }

  if (!user) return <Redirect href="/(auth)/welcome" />;
  if (user.primary_role === "faculty") return <Redirect href="/(faculty)/dashboard" />;
  if (user.primary_role === "proctor") return <Redirect href="/(proctor)/dashboard" />;
  if (user.primary_role === "coordinator" || user.primary_role === "admin") {
    return <Redirect href="/(admin)/dashboard" />;
  }
  return <Redirect href="/(student)/dashboard" />;
}
