import { useQuery } from "@tanstack/react-query";
import React, { useState } from "react";
import { ActivityIndicator, Pressable, Text, View } from "react-native";
import { Badge, Card, Screen, SectionTitle, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";

export default function SyllabusExplorer() {
  const c = usePalette();
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const { data: listData, isLoading } = useQuery({
    queryKey: ["syllabus-courses"],
    queryFn: async () => (await api.get("/syllabus/courses")).data,
  });

  const activeId = selectedId ?? listData?.courses?.[0]?.id;

  const { data: detail, isLoading: loadingDetail } = useQuery({
    queryKey: ["syllabus-detail", activeId],
    enabled: Boolean(activeId),
    queryFn: async () => (await api.get(`/syllabus/courses/${activeId}`)).data,
  });

  if (isLoading) {
    return (
      <Screen>
        <ActivityIndicator size="large" color={c.primary} style={{ marginTop: 40 }} />
      </Screen>
    );
  }

  return (
    <Screen>
      <SectionTitle
        title="Smart Syllabus Explorer"
        subtitle="AU R24 • Program → Semester → Course → Unit → Concept"
      />

      <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
        {listData?.courses?.map((course: any) => {
          const isSel = course.id === activeId;
          return (
            <Pressable
              key={course.id}
              onPress={() => setSelectedId(course.id)}
              style={{
                paddingHorizontal: 12,
                paddingVertical: 8,
                borderRadius: 12,
                backgroundColor: isSel ? c.primary : c.surface,
                borderWidth: 1,
                borderColor: isSel ? c.primary : c.border,
              }}
            >
              <Text style={{ color: isSel ? "#FFF" : c.text, fontWeight: "700", fontSize: 12 }}>
                {course.code}
              </Text>
            </Pressable>
          );
        })}
      </View>

      {loadingDetail || !detail ? (
        <ActivityIndicator color={c.primary} />
      ) : (
        <View style={{ gap: 12 }}>
          <Card style={{ gap: 8 }}>
            <View style={{ flexDirection: "row", justifyContent: "space-between", flexWrap: "wrap", gap: 6 }}>
              <Badge label={`${detail.code} • ${detail.level}`} tone="primary" />
              <Badge
                label={`CIE ${detail.assessment.cie_max} / SEE ${detail.assessment.see_max}`}
                tone="accent"
              />
            </View>
            <Text style={{ fontSize: 20, fontWeight: "900", color: c.text }}>{detail.title}</Text>
            <Text style={{ fontSize: 13, color: c.textMuted }}>
              {detail.category} • LTPC: {detail.ltpc} • Credits: {detail.credits}
            </Text>
            {detail.prerequisites?.length > 0 ? (
              <Text style={{ fontSize: 12, color: c.warning, fontWeight: "700" }}>
                Prerequisites: {detail.prerequisites.map((p: any) => `${p.code} (${p.title})`).join(", ")}
              </Text>
            ) : null}
          </Card>

          {detail.course_outcomes?.length > 0 ? (
            <Card style={{ gap: 6 }}>
              <Text style={{ fontWeight: "800", color: c.text, fontSize: 15 }}>Course Outcomes</Text>
              {detail.course_outcomes.map((co: any) => (
                <Text key={co.code} style={{ color: c.textMuted, fontSize: 13 }}>
                  <Text style={{ fontWeight: "800", color: c.primary }}>{co.code}: </Text>
                  {co.description}
                </Text>
              ))}
            </Card>
          ) : null}

          {detail.units?.map((u: any) => (
            <Card key={u.id} style={{ gap: 8 }}>
              <Text style={{ fontWeight: "800", color: c.text, fontSize: 15 }}>
                Unit {u.unit_number}: {u.title}
              </Text>
              {u.topics.map((t: any) => (
                <View key={t.id} style={{ paddingLeft: 10, borderLeftWidth: 2, borderLeftColor: c.accent, gap: 4 }}>
                  <Text style={{ fontWeight: "700", color: c.text, fontSize: 13 }}>{t.title}</Text>
                  <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 6 }}>
                    {t.concepts.map((con: any) => (
                      <Badge key={con.id} label={con.name} tone="primary" />
                    ))}
                  </View>
                </View>
              ))}
              {u.practice_notes ? (
                <Text style={{ fontSize: 12, color: c.textMuted, fontStyle: "italic" }}>
                  Practice: {u.practice_notes}
                </Text>
              ) : null}
            </Card>
          ))}
        </View>
      )}
    </Screen>
  );
}
