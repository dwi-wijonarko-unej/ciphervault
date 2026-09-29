from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.models import StoredFile, User
from backend.schemas.file import FileListResponse


class SearchService:
    @staticmethod
    def search_files(
        db: Session,
        user: User,
        query: str,
        page: int = 1,
        per_page: int = 20,
    ) -> FileListResponse:
        """
        Search files by filename (case-insensitive) for a specific user.

        Args:
            db: Database session
            user: Current user
            query: Search query string
            page: Page number (1-based)
            per_page: Items per page

        Returns:
            FileListResponse with search results
        """
        page = max(page, 1)
        per_page = max(min(per_page, 100), 1)

        # Search files owned by user (case-insensitive filename match)
        query_filter = (
            db.query(StoredFile)
            .filter(
                StoredFile.owner_id == user.id,
                StoredFile.is_directory == False,
                StoredFile.filename_original.ilike(f"%{query}%"),
            )
            .order_by(StoredFile.created_at.desc())
        )

        total = query_filter.count()
        items = query_filter.offset((page - 1) * per_page).limit(per_page).all()

        # Format response
        serialized_items = [
            {
                "id": item.id,
                "owner_id": item.owner_id,
                "filename_original": item.filename_original,
                "filename_stored": item.filename_stored,
                "file_size_original": item.file_size_original,
                "file_size_encrypted": item.file_size_encrypted,
                "file_size_formatted": f"{item.file_size_original / 1024:.1f} KB" if item.file_size_original < 1024 * 1024 else f"{item.file_size_original / (1024 * 1024):.1f} MB",
                "mime_type": item.mime_type,
                "encryption_type": item.encryption_type,
                "created_at": item.created_at,
            }
            for item in items
        ]

        return FileListResponse(
            items=serialized_items,
            total=total,
            page=page,
            per_page=per_page,
            total_pages=max((total + per_page - 1) // per_page, 1),
        )
