# Project Plan — CRUD REST API + Database

## Business Application
**News & Community Platform**  
A platform where users can register, create news posts, assign tags, choose categories, comment, react, and save posts to favourites.

---

## 1) Entities (8)

1. **users**
2. **news**
3. **comments**
4. **tags**
5. **reactions**
6. **categories**
7. **favourites**
8. **news_tags** (junction table for many-to-many relation between news and tags)

---

## 2) Functional Requirements (User Stories)

### users
- As a **Guest**, I can **register** an **Account**.
- As a **User**, I can **view** my **Profile**. **(auth)**
- As a **User**, I can **update** my **Profile**. **(auth, authorization: owner or admin)**
- As an **Admin**, I can **delete** a **User Account**. **(auth, authorization: admin)**

### news
- As a **User**, I can **create** a **News Post**. **(auth)**
- As a **User**, I can **edit** my **News Post**. **(auth, authorization: owner or admin)**
- As a **User**, I can **delete** my **News Post**. **(auth, authorization: owner or admin)**
- As a **User**, I can **publish/unpublish** my **News Post**. **(auth, authorization: owner or admin)**
- As a **Guest**, I can **view** a **published News Post**.
- As a **Guest**, I can **list/filter** **published News Posts**.
- As a **User**, I can **view** my own **draft and published News Posts**. **(auth)**

### comments
- As a **User**, I can **create** a **Comment** on a **News Post**. **(auth)**
- As a **User**, I can **edit** my **Comment**. **(auth, authorization: owner or admin)**
- As a **User**, I can **delete** my **Comment**. **(auth, authorization: owner or admin)**
- As a **Guest**, I can **view/list** **Comments** for a **published News Post**.

### tags
- As an **Admin**, I can **create** a **Tag**. **(auth, authorization: admin)**
- As an **Admin**, I can **rename** a **Tag**. **(auth, authorization: admin)**
- As an **Admin**, I can **delete** a **Tag**. **(auth, authorization: admin)**
- As a **User**, I can **assign** **Tags** to my **News Post**. **(auth, authorization: owner or admin)**
- As a **Guest**, I can **filter** **News Posts** by **Tag**.

### reactions
- As a **User**, I can **react** to a **News Post** (LIKE / DISLIKE). **(auth)**
- As a **User**, I can **change** my **Reaction** on a **News Post**. **(auth)**
- As a **User**, I can **remove** my **Reaction** from a **News Post**. **(auth)**
- As a **Guest**, I can **see** **Reaction counts** for a **News Post**.

### categories
- As a **User**, I can **choose** an existing **Category** for my **News Post**. **(auth)**
- As a **User**, I can **create and use** a new **Category** while creating/updating my **News Post** if it does not exist. **(auth)**
- As a **Guest**, I can **filter** **News Posts** by **Category**.

### favourites
- As a **User**, I can **add** a **News Post** to **Favourites**. **(auth)**
- As a **User**, I can **remove** a **News Post** from **Favourites**. **(auth)**
- As a **User**, I can **view** my **Favourite News Posts**. **(auth)**

### news_tags
- As the **System**, I can **store** the relationship between **News Posts** and **Tags**.
- As the **System**, I can ensure a **Tag** is not linked twice to the same **News Post**.

---

## 3) ERD (Entities, Attributes, PK/FK, Relationships)

> ERD includes: entities, attributes, data types, PK, FK, and relationship types.

### Main relationships
- **User 1 → N News**
- **User 1 → N Comments**
- **User 1 → N Reactions**
- **User 1 → N Favourites**
- **Category 1 → N News**
- **News 1 → N Comments**
- **News 1 → N Reactions**
- **News 1 → N Favourites**
- **News N ↔ N Tags** through **news_tags**

![ERD](img2.png)

---

## 4) Edge Cases

### users
- A user cannot register with an already used email.
- A user cannot register with an already used username.
- A deleted user should no longer be able to authenticate.
- A non-owner cannot update another user’s profile unless they are admin.
- A non-admin cannot delete another user.

### news
- A news post cannot be created with empty title or empty content.
- A guest cannot create, edit, delete, publish, or unpublish news.
- A user cannot edit/delete/publish another user’s news unless they are admin.
- A guest can only view published news.
- Draft news must not appear in public list endpoints.
- Filtering by invalid status should return validation error.
- Updating with no fields should return an error.
- A news post must belong to an existing user.
- A news post must have a valid category.

### comments
- A guest cannot create, edit, or delete comments.
- A user cannot edit/delete another user’s comment unless they are admin.
- A comment cannot be created for nonexistent news.
- A comment should not be added to inaccessible/nonexistent news.
- Empty comment content should be rejected.

### tags
- Duplicate tag names must not be allowed.
- Only admin can create, rename, or delete tags.
- Deleting a tag should remove its links from `news_tags`.
- Assigning the same tag twice to one news post must not create duplicate links.

### reactions
- A user can have only one reaction per news post.
- Reacting again should update the old reaction instead of creating a second one.
- A user cannot react to nonexistent news.
- Removing a reaction that does not exist should return an error.

### categories
- Duplicate category names must not be allowed.
- If category name already exists, it should be reused instead of creating a duplicate.
- Empty category names should be rejected.
- News cannot reference a nonexistent category.

### favourites
- A user can favourite a news post only once.
- A user cannot favourite nonexistent news.
- Removing a favourite that does not exist should return an error.
- A user can only view their own favourites.

### auth / logout
- Invalid credentials must not produce tokens.
- Expired token must be rejected.
- Logged-out token from blocklist must be rejected.
- Refresh with invalid/expired refresh token must be rejected.

---

## 5) Authentication Scenarios

### Actions allowed without authentication
- Register
- Login
- View published news
- List/filter published news
- View comments for published news
- View reaction counts
- Search users / view public profiles

### Actions requiring authentication
- View own profile
- Update own profile
- Create/edit/delete/publish/unpublish own news
- Create/edit/delete comments
- React to news
- Add/remove/view favourites
- View own draft/profile news

---

## 6) Authorization Scenarios

### Guest
- Can only read public data.

### User
- Can manage only their own profile, news, comments, reactions, and favourites.

### Admin
- Can delete users.
- Can create/rename/delete tags.
- Can override ownership restrictions where allowed by business logic.

---

## 7) Technical Implementation Notes

- REST API with async FastAPI endpoints
- SQLModel ORM with async DB sessions
- Routers split by module:
  - `users`
  - `news`
  - `comments`
  - `reactions`
  - `tags`
  - `auth`
  - `favourites`
- JWT authentication
- Authorization using current authenticated user + role/ownership checks
- Redis blocklist for logout
- Relationships configured to avoid N+1 with `selectinload`
- Migrations managed with Alembic
- Secrets stored in `.env`

---

## 8) Testing

All endpoints and edge cases must be tested in Postman / Insomnia:
- success cases
- validation errors
- not found cases
- unauthorized cases
- forbidden cases
- duplicate entity cases
- logout / blocklist cases