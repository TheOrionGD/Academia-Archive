# Database Schema — Argovisum

Argovisum uses two persistence layers:
1. **MongoDB (Cloud/Server)** via Mongoose ODM (`server/models/`).
2. **Room SQLite (Android Local)** via `AppDatabase` (`app/src/main/java/com/idianfuture/argovisum/data/local/`).

## 1. MongoDB Collections (Mongoose)

```mermaid
erDiagram
    USER ||--o{ SESSION : records
    USER ||--o{ SCORE : submits
    USER }o--o{ BADGE : earns
    ALGORITHM ||--o{ QUIZ : has

    USER {
        ObjectId _id
        string username UK
        string email UK
        string passwordHash
        number totalXp
        number level
        number studyTimeMinutes
        string[] enrolledDomains
        number dailyGoalMinutes
        ObjectId[] badges
        date createdAt
    }

    ALGORITHM {
        ObjectId _id
        string name
        string description
        string category
        object timeComplexity
        string spaceComplexity
        string[] useCases
        string difficulty
    }

    QUIZ {
        ObjectId _id
        string algorithmId
        string question
        string[] options
        number correctOptionIndex
        string explanation
    }

    BADGE {
        ObjectId _id
        string name
        string description
        string imageUrl
        string tier
        string criteria
    }

    SCORE {
        ObjectId _id
        ObjectId userId FK
        string algorithmId
        number score
        number totalQuestions
        number xpAwarded
        date createdAt
    }

    SESSION {
        ObjectId _id
        ObjectId userId FK
        number durationMinutes
        number xpEarned
        string[] algorithmsLearned
        number quizzesCompleted
        number accuracy
        date createdAt
    }
```

### Collection Details
- **`User`** (`server/models/User.js`): `username` (required, unique, trim), `email` (required, unique, lowercase), `passwordHash` (required), `totalXp` (default `0`), `level` (default `1`), `studyTimeMinutes` (default `0`), `enrolledDomains` (`[String]`), `dailyGoalMinutes` (default `30`), `badges` (`[ObjectId]` ref `Badge`), `createdAt` (default `Date.now`).
- **`Algorithm`** (`server/models/Algorithm.js`): `name` (required), `description` (required), `category` (required), `timeComplexity` (`{ best, average, worst }`), `spaceComplexity`, `useCases` (`[String]`), `difficulty` (`enum: ['Beginner', 'Intermediate', 'Advanced']`, default `'Beginner'`).
- **`Quiz`** (`server/models/Quiz.js`): `algorithmId` (required), `question` (required), `options` (`[String]`, required), `correctOptionIndex` (required), `explanation`.
- **`Badge`** (`server/models/Badge.js`): `name` (required), `description` (required), `imageUrl` (default `''`), `tier` (`enum: ['Bronze', 'Silver', 'Gold']`, default `'Bronze'`), `criteria`.
- **`Score`** (`server/models/Score.js`): `userId` (ref `User`, required), `algorithmId` (required), `score` (required), `totalQuestions` (required), `xpAwarded` (default `0`), `createdAt` (default `Date.now`).
- **`Session`** (`server/models/Session.js`): `userId` (ref `User`, required), `durationMinutes` (required), `xpEarned` (default `0`), `algorithmsLearned` (`[String]`), `quizzesCompleted` (default `0`), `accuracy` (default `0`), `createdAt` (default `Date.now`).

## 2. Android Room Database (`AppDatabase.kt`)

- **Database**: `AppDatabase` (`version = 1`, `exportSchema = false`).
- **Entities**: `UserEntity`, `BadgeEntity`, `SessionEntity`.
- **DAOs**: `UserDao`, `BadgeDao`, `SessionDao`.
