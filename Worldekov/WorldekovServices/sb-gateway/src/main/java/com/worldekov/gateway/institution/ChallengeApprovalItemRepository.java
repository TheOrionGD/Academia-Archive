package com.worldekov.gateway.institution;

import org.springframework.data.mongodb.repository.MongoRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface ChallengeApprovalItemRepository extends MongoRepository<ChallengeApprovalItem, String> {
    List<ChallengeApprovalItem> findByTenantId(String tenantId);
}
