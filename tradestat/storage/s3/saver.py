# Importation des modules
from io import BytesIO
from typing import Optional

# Module de manipulation de données
import pandas as pd

# Importation du module de connexion partagé (fourni par statflows)
from statflows.storage import S3Connection


# Classe de sauvegarde de données parquet sur un Bucket S3
class S3Saver(S3Connection):
    """Save Parquet data to Amazon S3 buckets.

    Args:
        s3_package (str, optional): Package to use for S3 connections
            (``'s3fs'`` or ``'boto3'``). Defaults to ``"boto3"``.

    Attributes:
        s3: The S3 connection object (initialised lazily).
        s3_package (str): The package being used for S3 connectivity.

    Examples:
        The saver is built without connecting:
        >>> saver = S3Saver()
        >>> saver.s3_package
        'boto3'

        Connecting and saving need a real bucket and credentials, hence
        ``+SKIP``:
        >>> saver.connect(
        ...     aws_access_key_id='YOUR_KEY',
        ...     aws_secret_access_key='YOUR_SECRET'
        ... )  # doctest: +SKIP
        >>> df = pd.DataFrame({'a': [1, 2]})
        >>> saver.save(bucket='my-bucket', key='path/to/file.parquet', obj=df)  # doctest: +SKIP
    """

    # Initialisation
    def __init__(self, s3_package: Optional[str] = "boto3") -> None:
        """Initialize the S3Saver with specified S3 package.

        Args:
            s3_package (str, optional): Package to use for S3 connections.
                Must be either ``'s3fs'`` or ``'boto3'``. Defaults to ``"boto3"``.
        """
        # Initialisation du parent
        super().__init__(s3_package=s3_package)

    # Méthode de connexion
    def connect(self, **kwargs) -> None:
        """Establish a connection to the S3 bucket.

        Args:
            **kwargs (Any): Additional keyword arguments for establishing the connection.
        """
        # Etablissement d'une connection
        return self._connect(**kwargs)

    # Méthode de sauvegarde
    def save(
        self, bucket: str, key: str, obj: Optional[pd.DataFrame] = None, **kwargs
    ) -> None:
        """Save a DataFrame to an S3 object in Parquet format.

        Args:
            bucket (str): The name of the S3 bucket.
            key (str): The S3 object key. Must end in ``.parquet``.
            obj: DataFrame to save.
            **kwargs (Any): Additional arguments forwarded to
                ``pandas.DataFrame.to_parquet``.

        Raises:
            ValueError: If the key does not end in ``.parquet``.

        Examples:
            Only Parquet is supported, checked before any connection:
            >>> df = pd.DataFrame({'a': [1, 2]})
            >>> S3Saver().save(bucket='my-bucket', key='data/table.csv', obj=df)
            Traceback (most recent call last):
                ...
            ValueError: Unsupported extension '.csv': only '.parquet' files are supported.

            Saving an object needs a real bucket and credentials, hence
            ``+SKIP``:
            >>> S3Saver().save(
            ...     bucket='my-bucket',
            ...     key='data/table.parquet',
            ...     obj=df,
            ... )  # doctest: +SKIP
        """
        # Extraction de l'extension
        extension = key.rsplit(".", 1)[-1].lower()
        # Vérification que l'extension est supportée
        if extension != "parquet":
            raise ValueError(
                f"Unsupported extension '.{extension}': only '.parquet' files are supported."
            )
        # Etablissement d'une connexion si nécessaire
        if not hasattr(self, "s3"):
            self.connect()
        # Sérialisation en mémoire puis upload
        buffer = BytesIO()
        obj.to_parquet(buffer, **kwargs)
        body = buffer.getvalue()
        if self.s3_package == "boto3":
            self.s3.put_object(Bucket=bucket, Key=key, Body=body)
        elif self.s3_package == "s3fs":
            with self.s3.open(f"{bucket}/{key}", "wb") as s3_file:
                s3_file.write(body)
