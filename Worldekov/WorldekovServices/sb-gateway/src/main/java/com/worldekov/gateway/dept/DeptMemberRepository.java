package com.worldekov.gateway.dept;

import org.springframework.data.mongodb.repository.MongoRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface DeptMemberRepository extends MongoRepository<DeptMember, String> {
    List<DeptMember> findByDeptId(String deptId);
}
