import { useQuery } from "@tanstack/react-query";
import React, { useState } from "react";
import { Text, TextInput, View } from "react-native";
import { Badge, Card, PrimaryButton, Screen, SectionTitle, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";

export default function FrictionScreen() {
  const c = usePalette();
  const [feedbackText, setFeedbackText] = useState(
    "I understand binary trees, but I struggle with inorder traversal."
  );
  const [submitting, setSubmitting] = useState(false);
  const [submitResult, setSubmitResult] = useState<any>(null);

  const { data: courses } = useQuery({
    queryKey: ["syllabus-courses"],
    queryFn: async () => (await api.get("/syllabus/courses")).data,
  });

  const dsCourse = courses?.courses?.find((x: any) => x.code === "241CS003") ?? courses?.courses?.[0];

  const { data: friction, refetch } = useQuery({
    queryKey: ["course-friction", dsCourse?.id],
    enabled: Boolean(dsCourse?.id),
    queryFn: async () => (await api.get(`/friction/courses/${dsCourse.id}`)).data,
  });

  async function handleSubmit() {
    if (!dsCourse) return;
    setSubmitting(true);
    try {
      const { data } = await api.post("/friction/feedback", {
        subject_id: dsCourse.id,
        text: feedbackText,
      });
      setSubmitResult(data);
      refetch();
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <Screen>
      <SectionTitle
        title="Academic Friction Detector"
        subtitle="Evidence-backed concept difficulty + anonymous student feedback"
      />

      <Card style={{ gap: 10 }}>
        <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
          <Text style={{ fontWeight: "800", color: c.text, fontSize: 15 }}>
            Submit Anonymous Feedback
          </Text>
          <Badge label="PII Scrubbed" tone="accent" />
        </View>
        <TextInput
          multiline
          numberOfLines={3}
          value={feedbackText}
          onChangeText={setFeedbackText}
          placeholder="Describe what you understand and what you struggle with..."
          placeholderTextColor={c.textMuted}
          style={{
            borderWidth: 1,
            borderColor: c.border,
            borderRadius: 10,
            padding: 12,
            color: c.text,
            minHeight: 78,
            textAlignVertical: "top",
          }}
        />
        <PrimaryButton
          label={`Analyze & Submit (${dsCourse?.code ?? "Course"})`}
          onPress={handleSubmit}
          loading={submitting}
          variant="accent"
        />
        {submitResult ? (
          <View style={{ backgroundColor: c.surfaceAlt, padding: 10, borderRadius: 10, gap: 4 }}>
            <Text style={{ fontSize: 12, fontWeight: "800", color: c.success }}>
              Stored Anonymously • Scrubbed: "{submitResult.scrubbed_preview}"
            </Text>
            {submitResult.mapped_concepts?.map((m: any, idx: number) => (
              <Text key={idx} style={{ fontSize: 12, color: c.textMuted }}>
                • Mapped to <Text style={{ fontWeight: "700", color: c.text }}>{m.concept}</Text> (sim{" "}
                {m.similarity}, sentiment {m.sentiment})
              </Text>
            ))}
          </View>
        ) : null}
      </Card>

      <SectionTitle
        title={`Concept Friction — ${friction?.subject?.code ?? "241CS003"}`}
        subtitle={`${friction?.total_anonymous_feedback ?? 0} anonymous submissions • k-anonymity ${
          friction?.k_anonymity_met ? "verified" : "pending"
        }`}
      />

      {friction?.concepts?.map((item: any) => (
        <Card key={item.concept_id} style={{ gap: 8 }}>
          <View style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}>
            <Text style={{ fontSize: 16, fontWeight: "800", color: c.text, flex: 1 }}>
              {item.concept_name}
            </Text>
            <Badge
              label={`Friction ${item.friction_score}`}
              tone={item.friction_score >= 60 ? "danger" : "warning"}
            />
          </View>
          <Text style={{ fontSize: 13, color: c.textMuted }}>
            Error Rate: {item.error_rate_percent}% • Sample: {item.sample_size} • Feedback mentions:{" "}
            {item.feedback_mentions} • Confidence: {item.confidence_band.toUpperCase()}
          </Text>
          {item.evidence?.suggested_intervention ? (
            <Text style={{ fontSize: 12, color: c.primary, fontWeight: "600" }}>
              Suggested Action: {item.evidence.suggested_intervention}
            </Text>
          ) : null}
        </Card>
      ))}
    </Screen>
  );
}
