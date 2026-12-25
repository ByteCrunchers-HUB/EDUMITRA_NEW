import { useQuery } from "@tanstack/react-query";
import React, { useState } from "react";
import { Pressable, Text, TextInput, View } from "react-native";
import { Badge, Card, PrimaryButton, Screen, SectionTitle, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";

const MODES = [
  { key: "explain", label: "Explain" },
  { key: "step_by_step", label: "Step-by-Step" },
  { key: "practice", label: "Practice Qs" },
];

export default function CompanionScreen() {
  const c = usePalette();
  const [mode, setMode] = useState("step_by_step");
  const [query, setQuery] = useState("Explain inorder traversal step by step");
  const [loading, setLoading] = useState(false);
  const [reply, setReply] = useState<any>(null);

  const { data: courses } = useQuery({
    queryKey: ["syllabus-courses"],
    queryFn: async () => (await api.get("/syllabus/courses")).data,
  });
  const dsCourse = courses?.courses?.find((x: any) => x.code === "241CS003") ?? courses?.courses?.[0];

  async function ask() {
    if (!dsCourse || !query.trim()) return;
    setLoading(true);
    try {
      const { data } = await api.post("/companion/ask", {
        subject_id: dsCourse.id,
        query,
        mode,
      });
      setReply(data);
    } finally {
      setLoading(false);
    }
  }

  return (
    <Screen>
      <SectionTitle
        title="AI Learning Companion"
        subtitle="RAG-grounded in approved Aditya University syllabi"
      />

      <View style={{ flexDirection: "row", gap: 8 }}>
        {MODES.map((m) => (
          <Pressable
            key={m.key}
            onPress={() => setMode(m.key)}
            style={{
              flex: 1,
              paddingVertical: 9,
              borderRadius: 10,
              alignItems: "center",
              backgroundColor: mode === m.key ? c.primary : c.surface,
              borderWidth: 1,
              borderColor: c.border,
            }}
          >
            <Text style={{ color: mode === m.key ? "#FFF" : c.text, fontWeight: "700", fontSize: 12 }}>
              {m.label}
            </Text>
          </Pressable>
        ))}
      </View>

      <Card style={{ gap: 10 }}>
        <TextInput
          multiline
          value={query}
          onChangeText={setQuery}
          placeholder="Ask about any syllabus concept..."
          placeholderTextColor={c.textMuted}
          style={{
            borderWidth: 1,
            borderColor: c.border,
            borderRadius: 10,
            padding: 12,
            color: c.text,
            minHeight: 70,
          }}
        />
        <PrimaryButton label={`Ask AI Tutor (${dsCourse?.code ?? ""})`} onPress={ask} loading={loading} />
      </Card>

      {reply ? (
        <Card style={{ gap: 10 }}>
          <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
            <Badge label={`Provider: ${reply.provider}`} tone="accent" />
            <Badge label={`${reply.citations?.length ?? 0} Citations`} tone="primary" />
          </View>
          <Text style={{ color: c.text, fontSize: 14, lineHeight: 21 }}>{reply.answer}</Text>
          {reply.citations?.length > 0 ? (
            <View style={{ borderTopWidth: 1, borderTopColor: c.border, paddingTop: 8, gap: 4 }}>
              <Text style={{ fontSize: 12, fontWeight: "800", color: c.textMuted }}>SYLLABUS CITATIONS</Text>
              {reply.citations.map((cit: any, idx: number) => (
                <Text key={idx} style={{ fontSize: 12, color: c.primary }}>
                  • {cit.label} (p.{cit.page})
                </Text>
              ))}
            </View>
          ) : null}
        </Card>
      ) : null}
    </Screen>
  );
}
