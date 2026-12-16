"""Ferramenta interna para descontinuar partes da API com aviso prévio.

Política (ver ``VERSIONAMENTO.md``): nada público é removido ou renomeado sem
antes passar um período emitindo ``DeprecationWarning`` com a versão em que
será removido e a alternativa.
"""

from __future__ import annotations

import functools
import warnings
from collections.abc import Callable
from typing import Any, TypeVar, cast

F = TypeVar("F", bound=Callable[..., object])


def deprecated(*, since: str, removed_in: str, alternative: str) -> Callable[[F], F]:
    """Marca uma função pública como descontinuada.

    Args:
        since: Versão em que a função passou a ser descontinuada.
        removed_in: Versão major em que ela será removida.
        alternative: O que usar no lugar, por exemplo ``"cpf.format"``.

    Returns:
        Um decorador que emite ``DeprecationWarning`` a cada chamada.

    Note:
        Complexidade: aplicar o decorador é O(1). Cada chamada da função
        decorada soma um custo fixo O(1) (um ``warnings.warn``) ao da própria
        função.

    Examples:
        >>> import warnings
        >>> @deprecated(since="0.3.0", removed_in="1.0.0", alternative="novo()")
        ... def antigo() -> int:
        ...     return 1
        >>> with warnings.catch_warnings(record=True) as caught:
        ...     warnings.simplefilter("always")
        ...     antigo()
        1
        >>> str(caught[0].message)
        'antigo() está descontinuada desde a 0.3.0 e será removida na 1.0.0. Use novo().'
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.

    def decorator(func: F) -> F:
        message = (
            f"{func.__name__}() está descontinuada desde a {since} e será "
            f"removida na {removed_in}. Use {alternative}."
        )

        @functools.wraps(func)
        def wrapper(*args: object, **kwargs: object) -> object:
            # stacklevel=2 aponta o aviso para a linha de quem chamou, não
            # para este wrapper; é isso que o usuário precisa corrigir.
            warnings.warn(message, DeprecationWarning, stacklevel=2)
            return func(*args, **kwargs)

        return cast(F, wrapper)

    return decorator


def renamed_parameter(
    old: str, new: str, *, since: str, removed_in: str
) -> Callable[[F], F]:
    """Aceita o nome antigo de um parâmetro renomeado, com aviso.

    O nome novo vale normalmente. O antigo continua funcionando até
    ``removed_in``, emitindo ``DeprecationWarning``. Passar os dois ao mesmo
    tempo é erro (``TypeError``), como em qualquer argumento repetido.

    Args:
        old: Nome antigo do parâmetro.
        new: Nome novo do parâmetro.
        since: Versão em que o nome antigo passou a ser descontinuado.
        removed_in: Versão major em que o nome antigo deixa de funcionar.

    Returns:
        Um decorador que traduz ``old`` para ``new``.

    Note:
        Complexidade: aplicar o decorador é O(1). Cada chamada soma O(1) de
        custo fixo (buscas em dicionário), fora o repasse dos argumentos, que é
        O(k) com k = número de argumentos nomeados.

    Examples:
        >>> import warnings
        >>> @renamed_parameter("masked", "with_mask", since="1.3.0", removed_in="2.0.0")
        ... def gerar(with_mask: bool = False) -> str:
        ...     return "com máscara" if with_mask else "sem máscara"
        >>> gerar(with_mask=True)
        'com máscara'
        >>> with warnings.catch_warnings(record=True) as caught:
        ...     warnings.simplefilter("always")
        ...     gerar(masked=True)
        'com máscara'
        >>> str(caught[0].message)
        "O parâmetro 'masked' de gerar() está descontinuado desde a 1.3.0 e será removido na 2.0.0. Use 'with_mask'."
    """  # noqa: E501 - a saída do doctest precisa ficar numa linha.

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> object:
            if old in kwargs:
                if new in kwargs:
                    raise TypeError(
                        f"{func.__name__}() recebeu '{old}' e '{new}'; use só '{new}'."
                    )
                warnings.warn(
                    f"O parâmetro '{old}' de {func.__name__}() está "
                    f"descontinuado desde a {since} e será removido na "
                    f"{removed_in}. Use '{new}'.",
                    DeprecationWarning,
                    stacklevel=2,
                )
                kwargs[new] = kwargs.pop(old)
            return func(*args, **kwargs)

        return cast(F, wrapper)

    return decorator
