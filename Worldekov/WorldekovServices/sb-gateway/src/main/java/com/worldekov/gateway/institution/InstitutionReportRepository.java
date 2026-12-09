package com.worldekov.gateway.institution;

import org.springframework.data.mongodb.repository.MongoRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface InstitutionReportRepository extends MongoRepository<InstitutionReport, String> {
    List<InstitutionReport> findByTenantId(String tenantId);
}
