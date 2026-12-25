import { Tabs } from "expo-router";
import { BookOpen, BrainCircuit, Flame, Home, User } from "lucide-react-native";
import React from "react";
import { usePalette } from "../../src/components/ui";

export default function StudentTabs() {
  const c = usePalette();
  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        tabBarActiveTintColor: c.primary,
        tabBarInactiveTintColor: c.textMuted,
        tabBarStyle: { backgroundColor: c.surface, borderTopColor: c.border },
      }}
    >
      <Tabs.Screen
        name="dashboard"
        options={{ title: "Home", tabBarIcon: ({ color, size }) => <Home color={color} size={size} /> }}
      />
      <Tabs.Screen
        name="syllabus"
        options={{ title: "Syllabus", tabBarIcon: ({ color, size }) => <BookOpen color={color} size={size} /> }}
      />
      <Tabs.Screen
        name="friction"
        options={{ title: "Friction", tabBarIcon: ({ color, size }) => <Flame color={color} size={size} /> }}
      />
      <Tabs.Screen
        name="companion"
        options={{ title: "AI Tutor", tabBarIcon: ({ color, size }) => <BrainCircuit color={color} size={size} /> }}
      />
      <Tabs.Screen
        name="profile"
        options={{ title: "Progress", tabBarIcon: ({ color, size }) => <User color={color} size={size} /> }}
      />
    </Tabs>
  );
}
