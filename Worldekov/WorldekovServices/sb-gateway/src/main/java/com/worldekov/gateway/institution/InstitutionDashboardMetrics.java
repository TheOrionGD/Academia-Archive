package com.worldekov.gateway.institution;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class InstitutionDashboardMetrics {
    private double totalEnergySaved;
    private double totalCarbonOffset;
    private int activeStudents;
    private int totalDepartments;
}
