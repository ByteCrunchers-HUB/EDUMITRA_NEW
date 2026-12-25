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

const QUICK_PROMPTS = [
  "Explain inorder traversal step by step",
  "How do LR and RL AVL rotations differ?",
  "Give me practice questions on BST traversal",
  "What is the attendance condonation fee?",
];

export default function CompanionScreen() {
  const c = usePalette();
  const [mode, setMode] = useState("step_by_step");
  const [query, setQuery] = useState(QUICK_PROMPTS[0]);
  const [loading, setLoading] = useState(false);
  const [reply, setReply] = useState<any>(null);

  const { data: courses } = useQuery({
    queryKey: ["syllabus-courses"],
    queryFn: async () => (await api.get("/syllabus/courses")).data,
  });
  const dsCourse = courses?.courses?.find((x: any) => x.code === "241CS003") ?? courses?.courses?.[0];

  async function ask(customQuery?: string) {
    const q = (customQuery ?? query).trim();
    if (!dsCourse || !q) return;
    setLoading(true);
    try {
      const { data } = await api.post("/companion/ask", {
        subject_id: dsCourse.id,
        query: q,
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
        subtitle="Gemini LLM + syllabus-grounded RAG with transparent fallback"
      />

      <View style={{ flexDirection: "row", gap: 8 }}>
        {MODES.map((m) => (
          <Pressable
            key={m.key}
            onPress={() => setMode(m.key)}
            style={{
              flex: 1,
              paddingVertical: 10,
              borderRadius: 10,
              alignItems: "center",
              backgroundColor: mode === m.key ? c.navy : c.surface,
              borderWidth: 1,
              borderColor: mode === m.key ? c.navy : c.border,
            }}
          >
            <Text style={{ color: mode === m.key ? "#FFF" : c.text, fontWeight: "700", fontSize: 12 }}>
              {m.label}
            </Text>
          </Pressable>
        ))}
      </View>

      <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 6 }}>
        {QUICK_PROMPTS.map((p) => (
          <Pressable
            key={p}
            onPress={() => {
              setQuery(p);
              ask(p);
            }}
            style={{
              backgroundColor: c.surface,
              borderWidth: 1,
              borderColor: c.border,
              paddingHorizontal: 10,
              paddingVertical: 6,
              borderRadius: 999,
            }}
          >
            <Text style={{ fontSize: 11, color: c.primary, fontWeight: "700" }}>{p}</Text>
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
            minHeight: 72,
          }}
        />
        <PrimaryButton label={`Ask AI Tutor (${dsCourse?.code ?? "241CS003"})`} onPress={() => ask()} loading={loading} />
      </Card>

      {reply ? (
        <Card style={{ gap: 10 }}>
          <View style={{ flexDirection: "row", justifyContent: "space-between", flexWrap: "wrap", gap: 6 }}>
            <Badge
              label={reply.llm_active ? `LIVE LLM: ${reply.provider}` : `RAG Fallback (${reply.provider})`}
              tone={reply.llm_active ? "success" : "warning"}
            />
            <Badge label={`${reply.citations?.length ?? 0} Citations`} tone="primary" />
          </View>
          {reply.fallback_reason ? (
            <Text style={{ fontSize: 11, color: c.warning, fontWeight: "600" }}>
              Fallback reason: {reply.fallback_reason}
            </Text>
          ) : null}
          <Text style={{ color: c.text, fontSize: 14, lineHeight: 22 }}>{reply.answer}</Text>
          {reply.citations?.length > 0 ? (
            <View style={{ borderTopWidth: 1, borderTopColor: c.border, paddingTop: 8, gap: 4 }}>
              <Text style={{ fontSize: 11, fontWeight: "800", color: c.textMuted }}>SYLLABUS CITATIONS</Text>
              {reply.citations.map((cit: any, idx: number) => (
                <Text key={idx} style={{ fontSize: 12, color: c.primary, fontWeight: "600" }}>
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
