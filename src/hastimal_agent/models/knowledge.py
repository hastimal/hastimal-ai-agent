from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class SocialLink(BaseModel):
    label: str
    url: str


class Venture(BaseModel):
    id: str
    name: str
    role: str
    summary: str
    tags: list[str]
    url: str


class Profile(BaseModel):
    id: str
    name: str
    tagline: str
    headline: str
    shortBio: str
    longBio: str
    location: str
    roles: list[str]
    featuredExpertise: list[str]
    ventures: list[Venture]
    socials: list[SocialLink]


class Patent(BaseModel):
    id: str
    jurisdiction: str
    number: str
    application: str
    title: str
    company: str
    filingDate: str
    status: str
    isGranted: bool = False
    inventors: str
    url: str
    sourceUrl: str


class CertificationProviderGroup(BaseModel):
    provider: str
    status: str
    count: int
    certifications: list[dict[str, Any]]


class RoadmapCertification(BaseModel):
    id: str
    name: str
    status: str
    target: str


class Credentials(BaseModel):
    credlyProfileUrl: str
    highlights: list[dict[str, Any]]
    earnedByProvider: list[CertificationProviderGroup]
    roadmap: list[RoadmapCertification]
    memberships: list[dict[str, Any]]


class KnowledgeStats(BaseModel):
    publishedIeeePapers: int
    publishedJournals: int
    publishedBookChapters: int
    thesisCount: int
    acceptedForthcoming: int
    patentsFiled: int
    forthcomingBooks: int
    verifiedEbooks: int
    corporatePublications: int
    externalArticles: int
    talksCompleted2026: int
    talksUpcoming2027: int
    mediaAppearances: int
    editorialPress: int
    expertPanels: int
    upstreamContributions: int
    publicRepositories: int
    earnedCertifications: int
    roadmapCertifications: int
    memberships: int
    communityLeadershipRoles: int
    judgingCompleted2026: int
    judgingUpcoming2027: int
    mentoringPrograms: int
    expertiseAreas: int


class KnowledgeBase(BaseModel):
    model_config = ConfigDict(extra="allow")

    schemaVersion: str
    sourceCommit: str
    generatedAt: str
    site: str = Field(default="https://hastimal.com")
    profile: Profile
    expertise: list[dict[str, Any]]
    publications: dict[str, Any]
    patents: list[Patent]
    books: dict[str, Any]
    articles: list[dict[str, Any]]
    talks: dict[str, Any]
    media: dict[str, Any]
    projects: dict[str, Any]
    credentials: Credentials
    community: dict[str, Any]
    stats: KnowledgeStats
