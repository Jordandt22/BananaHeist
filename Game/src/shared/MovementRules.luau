--!strict
-- Pure stamina and speed rules. No services, so tests/MovementRules.spec.luau can check them.
local MovementRules = {}

export type Stamina = {
	share: number, -- 0 (empty) to 1 (full)
	winded: boolean, -- ran empty and has not recovered yet
}

type StaminaConfig = { SprintSeconds: number, RefillSeconds: number, RecoverShare: number }
type SpeedConfig = { WalkSpeed: number, SprintSpeed: number, CrouchSpeed: number }

function MovementRules.stepStamina(
	stamina: Stamina,
	dt: number,
	sprinting: boolean,
	config: StaminaConfig
): Stamina
	local change = if sprinting then -dt / config.SprintSeconds else dt / config.RefillSeconds
	local share = math.clamp(stamina.share + change, 0, 1)
	local winded = share <= 0 or (stamina.winded and share < config.RecoverShare)
	return { share = share, winded = winded }
end

function MovementRules.getSpeed(crouching: boolean, sprinting: boolean, config: SpeedConfig): number
	if crouching then
		return config.CrouchSpeed
	end
	return if sprinting then config.SprintSpeed else config.WalkSpeed
end

return MovementRules
