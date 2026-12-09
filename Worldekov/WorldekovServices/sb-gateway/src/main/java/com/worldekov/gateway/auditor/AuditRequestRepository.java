package com.worldekov.gateway.auditor;

import org.springframework.data.mongodb.repository.MongoRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface AuditRequestRepository extends MongoRepository<AuditRequest, String> {
}
