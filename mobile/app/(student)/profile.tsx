import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "expo-router";
import React, { useState } from "react";
import { Pressable, Text, View } from "react-native";
import { TrendLineChart } from "../../src/components/charts";
import { Badge, Card, PrimaryButton, Screen, SectionTitle, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";
import { useAuthStore } from "../../src/store/authStore";

export default function TargetedQuizAndProgress() {
  const c = usePalette();
  const router = useRouter();
  const qc = useQueryClient();
  const { theme, toggleTheme, clearSession } = useAuthStore();

  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<any>(null);

  const { data: quiz } = useQuery({
    queryKey: ["demo-practice-quiz"],
    queryFn: async () => (await api.get("/demo/student/practice-quiz")).data,
  });

  const { data: analytics } = useQuery({
    queryKey: ["demo-student-analytics"],
    queryFn: async () => (await api.get("/demo/student/analytics")).data,
  });

  async function submitQuiz() {
    setSubmitting(true);
    try {
      const { data } = await api.post("/demo/student/practice-quiz/submit", { answers });
      setResult(data);
      qc.invalidateQueries({ queryKey: ["demo-student-analytics"] });
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <Screen>
      <Badge label="TARGETED ASSESSMENT & PROGRESS TRACKING" tone="primary" />
      <SectionTitle
        title="Practice Quiz"
        subtitle="Scores deterministically & updates your mastery trend live"
      />

      {analytics?.progress_trend ? (
        <Card style={{ gap: 6 }}>
          <Text style={{ fontSize: 13, fontWeight: "800", color: c.text }}>Live Mastery Trend</Text>
          <TrendLineChart data={result?.updated_trend ?? analytics.progress_trend} />
        </Card>
      ) : null}

      {quiz?.questions?.map((q: any, idx: number) => (
        <Card key={q.id} style={{ gap: 8 }}>
          <View style={{ flexDirection: "row", justifyContent: "space-between" }}>
            <Badge label={`Q${idx + 1} • ${q.concept}`} tone="accent" />
            <Text style={{ fontSize: 11, color: c.textMuted, fontWeight: "700" }}>{q.subject}</Text>
          </View>
          <Text style={{ fontSize: 14, fontWeight: "700", color: c.text }}>{q.prompt}</Text>
          <View style={{ gap: 6 }}>
            {q.options.map((opt: string, oi: number) => {
              const selected = answers[q.id] === oi;
              return (
                <Pressable
                  key={oi}
                  onPress={() => setAnswers((prev) => ({ ...prev, [q.id]: oi }))}
                  style={{
                    padding: 10,
                    borderRadius: 10,
                    borderWidth: 1.5,
                    borderColor: selected ? c.primary : c.border,
                    backgroundColor: selected ? c.primary + "16" : c.bg,
                  }}
                >
                  <Text style={{ color: selected ? c.primary : c.text, fontWeight: selected ? "800" : "500", fontSize: 13 }}>
                    {opt}
                  </Text>
                </Pressable>
              );
            })}
          </View>
        </Card>
      ))}

      <PrimaryButton
        label={`Submit Quiz (${Object.keys(answers).length}/${quiz?.questions?.length ?? 5} answered)`}
        onPress={submitQuiz}
        loading={submitting}
      />

      {result ? (
        <Card style={{ gap: 8, borderColor: c.accent, borderWidth: 1.5 }}>
          <Badge
            label={`Score: ${result.score_percent}% (${result.correct}/${result.total})`}
            tone={result.score_percent >= 70 ? "success" : "warning"}
          />
          {result.weak_concepts?.length > 0 ? (
            <Text style={{ fontSize: 13, color: c.danger, fontWeight: "700" }}>
              Focus next: {result.weak_concepts.join(", ")}
            </Text>
          ) : (
            <Text style={{ fontSize: 13, color: c.success, fontWeight: "700" }}>
              All tested concepts mastered! Trend updated.
            </Text>
          )}
          {result.breakdown.map((b: any) => (
            <Text key={b.question_id} style={{ fontSize: 12, color: c.textMuted }}>
              {b.is_correct ? "✓" : "✗"} <Text style={{ fontWeight: "700", color: c.text }}>{b.concept}:</Text> {b.explanation}
            </Text>
          ))}
        </Card>
      ) : null}

      <View style={{ gap: 10, marginTop: 8 }}>
        <PrimaryButton
          label={`Switch to ${theme === "light" ? "Dark" : "Light"} Mode`}
          variant="outline"
          onPress={toggleTheme}
        />
        <PrimaryButton
          label="Sign Out"
          variant="accent"
          onPress={async () => {
            await clearSession();
            router.replace("/(auth)/welcome");
          }}
        />
      </View>
    </Screen>
  );
}
