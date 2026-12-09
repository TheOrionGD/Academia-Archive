package com.worldekov.gateway.institution;

import org.springframework.data.mongodb.repository.MongoRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface ExecutiveReportScheduleRepository extends MongoRepository<ExecutiveReportSchedule, String> {
    List<ExecutiveReportSchedule> findByTenantId(String tenantId);
}
