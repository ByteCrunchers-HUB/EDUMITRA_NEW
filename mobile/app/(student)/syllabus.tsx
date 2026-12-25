import { useQuery } from "@tanstack/react-query";
import React, { useState } from "react";
import { ActivityIndicator, Pressable, Text, View } from "react-native";
import { Badge, Card, Screen, SectionTitle, usePalette } from "../../src/components/ui";
import { api } from "../../src/services/api";

export default function SyllabusExplorer() {
  const c = usePalette();
  const [selectedCode, setSelectedCode] = useState<string>("241CS003");
  const [openUnits, setOpenUnits] = useState<Record<string, boolean>>({ "241CS003-3": true });

  const { data, isLoading } = useQuery({
    queryKey: ["demo-syllabus-tree"],
    queryFn: async () => (await api.get("/demo/syllabus-tree")).data,
  });

  if (isLoading || !data) {
    return (
      <Screen>
        <ActivityIndicator size="large" color={c.primary} style={{ marginTop: 40 }} />
      </Screen>
    );
  }

  const subject = data.subjects.find((s: any) => s.code === selectedCode) ?? data.subjects[0];

  const toggleUnit = (key: string) => setOpenUnits((prev) => ({ ...prev, [key]: !prev[key] }));

  return (
    <Screen>
      <SectionTitle
        title="Aditya University Syllabus"
        subtitle="Subject → Unit → Topic → Subtopic → Prerequisite"
      />

      {/* Subject Pills */}
      <View style={{ flexDirection: "row", flexWrap: "wrap", gap: 8 }}>
        {data.subjects.map((s: any) => {
          const active = s.code === subject.code;
          return (
            <Pressable
              key={s.code}
              onPress={() => setSelectedCode(s.code)}
              style={{
                paddingHorizontal: 12,
                paddingVertical: 8,
                borderRadius: 12,
                backgroundColor: active ? c.navy : c.surface,
                borderWidth: 1,
                borderColor: active ? c.navy : c.border,
              }}
            >
              <Text style={{ color: active ? "#FFF" : c.text, fontWeight: "800", fontSize: 12 }}>
                {s.code}
              </Text>
            </Pressable>
          );
        })}
      </View>

      {/* Subject Header */}
      <Card style={{ backgroundColor: c.navy, borderColor: c.navy, gap: 6 }}>
        <View style={{ flexDirection: "row", gap: 8 }}>
          <Badge label={`${subject.code} • ${subject.level}`} tone="accent" />
          <Badge label={subject.scheme} tone="primary" />
        </View>
        <Text style={{ color: "#FFFFFF", fontSize: 21, fontWeight: "900" }}>{subject.title}</Text>
        <Text style={{ color: "#CBD5E1", fontSize: 12 }}>
          LTPC: {subject.ltpc} • Credits: {subject.credits} • Official R24 Hierarchy
        </Text>
      </Card>

      {/* Expandable Unit -> Topic -> Subtopic -> Prerequisite Tree */}
      {subject.units.map((u: any) => {
        const key = `${subject.code}-${u.unit_number}`;
        const isOpen = Boolean(openUnits[key]);
        return (
          <Card key={key} style={{ gap: 10 }}>
            <Pressable
              onPress={() => toggleUnit(key)}
              style={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center" }}
            >
              <View style={{ flex: 1 }}>
                <Text style={{ fontSize: 11, fontWeight: "800", color: c.primary }}>
                  UNIT {u.unit_number}
                </Text>
                <Text style={{ fontSize: 16, fontWeight: "800", color: c.text }}>{u.title}</Text>
              </View>
              <Text style={{ fontSize: 18, color: c.primary, fontWeight: "900" }}>
                {isOpen ? "−" : "+"}
              </Text>
            </Pressable>

            {isOpen
              ? u.topics.map((t: any) => (
                  <View
                    key={t.title}
                    style={{
                      paddingLeft: 12,
                      borderLeftWidth: 3,
                      borderLeftColor: c.accent,
                      gap: 8,
                    }}
                  >
                    <Text style={{ fontSize: 14, fontWeight: "800", color: c.text }}>
                      Topic: {t.title}
                    </Text>
                    {t.subtopics.map((sub: any) => (
                      <View
                        key={sub.name}
                        style={{
                          backgroundColor: c.surfaceAlt,
                          padding: 10,
                          borderRadius: 10,
                          gap: 3,
                        }}
                      >
                        <Text style={{ fontSize: 13, fontWeight: "700", color: c.text }}>
                          • {sub.name}
                        </Text>
                        <Text style={{ fontSize: 11, color: c.warning, fontWeight: "700" }}>
                          Prerequisite → {sub.prerequisite}
                        </Text>
                      </View>
                    ))}
                  </View>
                ))
              : null}
          </Card>
        );
      })}
    </Screen>
  );
}
