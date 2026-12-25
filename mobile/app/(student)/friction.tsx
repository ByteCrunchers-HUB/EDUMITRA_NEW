import React, { useState } from "react";
import { Pressable, Text, TextInput, View } from "react-native";
import { Badge, Card, PrimaryButton, Screen, SectionTitle, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";

const EXAMPLES = [
  "I understand binary trees, but I struggle with inorder traversal using a stack.",
  "AVL tree LR double rotation is confusing during exams.",
  "BCNF decomposition steps feel unclear with composite candidate keys.",
];

export default function FrictionScreen() {
  const c = usePalette();
  const [section, setSection] = useState("C");
  const [text, setText] = useState(EXAMPLES[0]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);

  async function analyze() {
    if (!text.trim()) return;
    setLoading(true);
    try {
      const { data } = await api.post("/demo/feedback/analyze", { text, section });
      setResult(data);
    } finally {
      setLoading(false);
    }
  }

  return (
    <Screen>
      <Badge label="ANONYMOUS NLP PIPELINE • PII SCRUBBED" tone="accent" />
      <SectionTitle
        title="Academic Friction & Feedback"
        subtitle="Contrastive clause NLP maps exactly what you know vs. where you struggle"
      />

      <Card style={{ gap: 10 }}>
        <View style={{ flexDirection: "row", gap: 6, alignItems: "center" }}>
          <Text style={{ fontSize: 12, fontWeight: "700", color: c.textMuted, marginRight: 4 }}>Section:</Text>
          {["A", "B", "C", "D"].map((s) => (
            <Pressable
              key={s}
              onPress={() => setSection(s)}
              style={{
                paddingHorizontal: 12,
                paddingVertical: 6,
                borderRadius: 8,
                backgroundColor: section === s ? c.primary : c.surfaceAlt,
              }}
            >
              <Text style={{ color: section === s ? "#FFF" : c.text, fontWeight: "800", fontSize: 12 }}>{s}</Text>
            </Pressable>
          ))}
        </View>

        <TextInput
          multiline
          value={text}
          onChangeText={setText}
          placeholder="Example: My roll no is 24A91A0501. I understand X, but I struggle with Y..."
          placeholderTextColor={c.textMuted}
          style={{
            borderWidth: 1,
            borderColor: c.border,
            borderRadius: 12,
            padding: 12,
            color: c.text,
            minHeight: 86,
            textAlignVertical: "top",
          }}
        />

        <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 6 }}>
          {EXAMPLES.map((ex, i) => (
            <Pressable
              key={i}
              onPress={() => setText(ex)}
              style={{ backgroundColor: c.surfaceAlt, paddingHorizontal: 10, paddingVertical: 5, borderRadius: 999 }}
            >
              <Text style={{ fontSize: 11, color: c.primary, fontWeight: "700" }}>Try Example {i + 1}</Text>
            </Pressable>
          ))}
        </View>

        <PrimaryButton label="Run NLP Analysis & Submit Anonymously" onPress={analyze} loading={loading} variant="accent" />
      </Card>

      {result ? (
        <Card style={{ gap: 10 }}>
          <Badge label={`Saved Anonymously • Total Feedback: ${result.total_feedback}`} tone="success" />
          <Text style={{ fontSize: 12, color: c.textMuted }}>
            <Text style={{ fontWeight: "800", color: c.text }}>Scrubbed Text: </Text>
            {result.scrubbed_text}
          </Text>
          <View style={{ gap: 6 }}>
            <Text style={{ fontSize: 13, fontWeight: "800", color: c.text }}>Mapped Syllabus Concepts</Text>
            {result.mapped_concepts.map((m: any, i: number) => (
              <View key={i} style={{ flexDirection: "row", justifyContent: "space-between", backgroundColor: c.surfaceAlt, padding: 8, borderRadius: 8 }}>
                <Text style={{ fontSize: 13, fontWeight: "700", color: c.text }}>{m.concept}</Text>
                <Badge
                  label={m.sentiment < 0 ? `Struggle (${m.similarity})` : `Clear (${m.similarity})`}
                  tone={m.sentiment < 0 ? "danger" : "success"}
                />
              </View>
            ))}
          </View>
          <View style={{ gap: 6 }}>
            <Text style={{ fontSize: 13, fontWeight: "800", color: c.text }}>Live Topic Clusters (Faculty View)</Text>
            {result.updated_clusters.slice(0, 4).map((cl: any) => (
              <View key={cl.theme} style={{ flexDirection: "row", justifyContent: "space-between" }}>
                <Text style={{ fontSize: 12, color: c.textMuted, flex: 1 }}>• {cl.theme}</Text>
                <Text style={{ fontSize: 12, fontWeight: "800", color: c.primary }}>{cl.mentions} mentions</Text>
              </View>
            ))}
          </View>
        </Card>
      ) : null}
    </Screen>
  );
}
